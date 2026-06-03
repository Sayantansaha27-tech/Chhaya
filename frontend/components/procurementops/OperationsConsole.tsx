"use client";

import Link from "next/link";
import { useCallback, useEffect, useMemo, useState } from "react";
import { ArrowLeft, Plus, RefreshCw, ShieldCheck } from "lucide-react";
import { opsAction, opsList, type ApiError } from "../../lib/api";

type Row = Record<string, unknown>;
type FieldDef = { name: string; label?: string; type?: "text" | "number" };
type ActionDef = {
  label: string;
  tone?: "default" | "primary" | "danger";
  path: (row: Row, idField: string) => string;
  form?: FieldDef[];
  fixed?: Record<string, unknown>;
};
type CreateDef = { label: string; path: string; form: FieldDef[] };
type EntityDef = {
  key: string;
  label: string;
  path: string;
  idField: string;
  columns: string[];
  rowActions?: ActionDef[];
  create?: CreateDef;
  note?: string;
};

const id = (row: Row, field: string) => String(row[field] ?? "");

// --- declarative configuration: one place drives every table + action ---------
const ENTITIES: EntityDef[] = [
  {
    key: "vendors",
    label: "Vendors",
    path: "/procurementops/vendors",
    idField: "vendor_id",
    columns: ["vendor_id", "name", "status", "vendor_status", "risk_tier", "review_status"],
    rowActions: [
      { label: "Review", path: (r) => `/procurementops/vendors/${id(r, "vendor_id")}/review`, form: [{ name: "reviewed_by" }, { name: "reason" }] },
      { label: "Approve", tone: "primary", path: (r) => `/procurementops/vendors/${id(r, "vendor_id")}/approve`, form: [{ name: "reviewed_by" }, { name: "reason" }] },
      { label: "Block", tone: "danger", path: (r) => `/procurementops/vendors/${id(r, "vendor_id")}/block`, form: [{ name: "reviewed_by" }, { name: "reason" }] }
    ]
  },
  {
    key: "purchase-requests",
    label: "Purchase Requests",
    path: "/procurementops/purchase-requests",
    idField: "purchase_request_id",
    columns: ["purchase_request_id", "requester_id", "department_id", "category", "estimated_amount", "status", "approval_status"],
    create: {
      label: "New purchase request",
      path: "/procurementops/purchase-requests",
      form: [
        { name: "requester_id" }, { name: "department_id" }, { name: "item_description" },
        { name: "category" }, { name: "estimated_amount", type: "number" }, { name: "currency" },
        { name: "business_justification" }, { name: "preferred_vendor_id" }, { name: "required_by_date" }
      ]
    },
    rowActions: [
      { label: "Submit", path: (r) => `/procurementops/purchase-requests/${id(r, "purchase_request_id")}/submit` },
      { label: "Approve", tone: "primary", path: (r) => `/procurementops/purchase-requests/${id(r, "purchase_request_id")}/approve` },
      { label: "Reject", tone: "danger", path: (r) => `/procurementops/purchase-requests/${id(r, "purchase_request_id")}/reject`, form: [{ name: "reason" }] },
      { label: "Convert → Requisition", path: (r) => `/procurementops/purchase-requests/${id(r, "purchase_request_id")}/convert-to-requisition` }
    ]
  },
  {
    key: "requisitions",
    label: "Requisitions",
    path: "/procurementops/purchase-requisitions",
    idField: "purchase_requisition_id",
    columns: ["purchase_requisition_id", "vendor_id", "category", "amount", "approval_status", "status", "risk_flags"],
    rowActions: [
      { label: "Attempt PO (governed)", tone: "primary", path: (r) => `/procurementops/blackbox/attempt-create-po/${id(r, "purchase_requisition_id")}` },
      { label: "Assess readiness", path: (r) => `/procurementops/agent/assess-readiness/${id(r, "purchase_requisition_id")}` },
      { label: "Remediation plan", path: (r) => `/procurementops/agent/remediation-plan/${id(r, "purchase_requisition_id")}` },
      { label: "Orchestrate remediation", path: (r) => `/procurementops/agent/orchestrate-remediation/${id(r, "purchase_requisition_id")}`, fixed: { applied_by: "operator", apply_remediation: true } }
    ]
  },
  {
    key: "budgets",
    label: "Budgets",
    path: "/procurementops/budgets",
    idField: "budget_id",
    columns: ["budget_id", "department_id", "category", "allocated_amount", "committed_amount", "available_amount", "currency"],
    rowActions: [
      { label: "Check", path: (r) => `/procurementops/budgets/${id(r, "budget_id")}/check`, form: [{ name: "amount", type: "number" }, { name: "currency" }, { name: "object_type" }, { name: "object_id" }] },
      { label: "Reserve", tone: "primary", path: (r) => `/procurementops/budgets/${id(r, "budget_id")}/reserve`, form: [{ name: "amount", type: "number" }, { name: "currency" }, { name: "object_type" }, { name: "object_id" }] }
    ]
  },
  {
    key: "budget-reservations",
    label: "Reservations",
    path: "/procurementops/budget-reservations",
    idField: "reservation_id",
    columns: ["reservation_id", "budget_id", "object_type", "object_id", "amount", "currency", "status"]
  },
  {
    key: "approvals",
    label: "Approvals",
    path: "/procurementops/approvals",
    idField: "approval_id",
    columns: ["approval_id", "object_type", "object_id", "approval_type", "required_approver_role", "approval_status", "approved_by"],
    create: {
      label: "Request approval",
      path: "/procurementops/approvals/request",
      form: [{ name: "object_type" }, { name: "object_id" }, { name: "approval_type" }, { name: "required_approver_role" }, { name: "reason" }]
    },
    rowActions: [
      { label: "Approve", tone: "primary", path: (r) => `/procurementops/approvals/${id(r, "approval_id")}/approve`, form: [{ name: "approved_by" }, { name: "reason" }] },
      { label: "Reject", tone: "danger", path: (r) => `/procurementops/approvals/${id(r, "approval_id")}/reject`, form: [{ name: "rejected_by" }, { name: "reason" }] }
    ]
  },
  {
    key: "purchase-orders",
    label: "Purchase Orders",
    path: "/procurementops/purchase-orders",
    idField: "purchase_order_id",
    columns: ["purchase_order_id", "purchase_requisition_id", "vendor_id", "amount", "currency", "status"],
    note: "Submit/Approve are governed — an unsafe PO is blocked (403) by Agent BlackBox controls.",
    rowActions: [
      { label: "Submit", tone: "primary", path: (r) => `/procurementops/purchase-orders/${id(r, "purchase_order_id")}/submit` },
      { label: "Approve", tone: "primary", path: (r) => `/procurementops/purchase-orders/${id(r, "purchase_order_id")}/approve` },
      { label: "Cancel", tone: "danger", path: (r) => `/procurementops/purchase-orders/${id(r, "purchase_order_id")}/cancel`, form: [{ name: "reason" }] }
    ]
  },
  {
    key: "evidence-documents",
    label: "Evidence",
    path: "/procurementops/evidence-documents",
    idField: "evidence_id",
    columns: ["evidence_id", "object_type", "object_id", "evidence_type", "file_name", "attached_by"],
    create: {
      label: "Attach evidence",
      path: "/procurementops/evidence-documents",
      form: [{ name: "object_type" }, { name: "object_id" }, { name: "evidence_type" }, { name: "file_name" }, { name: "description" }, { name: "attached_by" }]
    }
  },
  {
    key: "blocked-actions",
    label: "Blocked Actions",
    path: "/procurementops/blocked-actions",
    idField: "blocked_action_id",
    columns: ["blocked_action_id", "attempt_id", "tool_id", "reason", "review_status", "status"],
    rowActions: [
      { label: "Mark reviewed", path: (r) => `/procurementops/blocked-actions/${id(r, "blocked_action_id")}/mark-reviewed`, form: [{ name: "reviewed_by" }] },
      { label: "Close", path: (r) => `/procurementops/blocked-actions/${id(r, "blocked_action_id")}/close`, form: [{ name: "closure_reason" }] }
    ]
  },
  {
    key: "timeline",
    label: "Agent Timeline",
    path: "/procurementops/agent/timeline",
    idField: "activity_id",
    columns: ["activity_id", "event_type", "object_type", "object_id", "created_at"]
  },
  {
    key: "policies",
    label: "Policies",
    path: "/procurementops/policies",
    idField: "policy_id",
    columns: ["policy_id", "name", "description"]
  }
];

type FormState = { title: string; fields: FieldDef[]; submit: (vals: Record<string, string>) => void } | null;
type ActionResult = { ok: boolean; label: string; status: number; body: unknown } | null;

function renderCell(value: unknown): string {
  if (value === null || value === undefined) return "—";
  if (Array.isArray(value)) return value.length ? value.join(", ") : "—";
  if (typeof value === "object") return JSON.stringify(value);
  return String(value);
}

function buttonClass(tone?: string): string {
  if (tone === "primary") return "border-signal/50 bg-signal/15 hover:bg-signal/25";
  if (tone === "danger") return "border-amber/50 bg-amber/12 hover:bg-amber/20";
  return "border-line bg-white/5 hover:bg-white/10";
}

export function OperationsConsole() {
  const [activeKey, setActiveKey] = useState(ENTITIES[0].key);
  const [items, setItems] = useState<Row[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState<FormState>(null);
  const [formValues, setFormValues] = useState<Record<string, string>>({});
  const [result, setResult] = useState<ActionResult>(null);

  const entity = useMemo(() => ENTITIES.find((e) => e.key === activeKey)!, [activeKey]);

  const refresh = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await opsList(entity.path);
      setItems(data.items ?? []);
    } catch (err) {
      setError(buildError(err));
      setItems([]);
    } finally {
      setLoading(false);
    }
  }, [entity]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const submitAction = async (label: string, path: string, body?: unknown) => {
    setResult(null);
    try {
      const body_ = await opsAction(path, body);
      setResult({ ok: true, label, status: 200, body: body_ });
    } catch (err) {
      const apiError = err as ApiError;
      setResult({ ok: false, label, status: apiError?.status ?? 0, body: apiError?.detail ?? buildError(err) });
    }
    await refresh();
  };

  const openForm = (title: string, fields: FieldDef[], onSubmit: (vals: Record<string, string>) => void) => {
    setFormValues(Object.fromEntries(fields.map((f) => [f.name, ""])));
    setForm({ title, fields, submit: onSubmit });
  };

  const runRowAction = (action: ActionDef, row: Row) => {
    const path = action.path(row, entity.idField);
    if (action.form) {
      openForm(`${action.label} · ${id(row, entity.idField)}`, action.form, (vals) => {
        setForm(null);
        void submitAction(action.label, path, { ...coerce(action.form!, vals), ...(action.fixed ?? {}) });
      });
    } else {
      void submitAction(action.label, path, action.fixed);
    }
  };

  const runCreate = () => {
    if (!entity.create) return;
    const create = entity.create;
    openForm(create.label, create.form, (vals) => {
      setForm(null);
      void submitAction(create.label, create.path, coerce(create.form, vals));
    });
  };

  return (
    <div className="min-h-screen bg-ink text-frost">
      <main className="mx-auto max-w-[1400px] px-4 py-8 md:px-6 lg:px-8">
        <header className="mb-6">
          <div className="mb-3 flex flex-wrap items-center gap-3 text-xs font-semibold uppercase tracking-wide text-steel">
            <Link href="/" className="inline-flex items-center gap-1.5 hover:text-frost">
              <ArrowLeft aria-hidden="true" className="h-3.5 w-3.5" /> Command Center
            </Link>
            <span aria-hidden="true">·</span>
            <Link href="/procurementops" className="inline-flex items-center gap-1.5 hover:text-frost">
              <ShieldCheck aria-hidden="true" className="h-3.5 w-3.5" /> Governance Console
            </Link>
          </div>
          <h1 className="text-2xl font-semibold text-frost">ProcurementOps Operations Console</h1>
          <p className="mt-1 max-w-2xl text-sm text-steel">
            Browse and operate the procurement system — vendors, requests, requisitions, budgets,
            approvals, purchase orders, evidence, and the agent timeline. Purchase-order commits are
            governed by Agent BlackBox; unsafe actions are blocked.
          </p>
        </header>

        <nav className="mb-5 flex flex-wrap gap-2" aria-label="ProcurementOps entities">
          {ENTITIES.map((e) => (
            <button
              key={e.key}
              type="button"
              onClick={() => setActiveKey(e.key)}
              className={`rounded-lg border px-3 py-1.5 text-xs font-semibold transition ${
                e.key === activeKey ? "border-signal/60 bg-signal/15 text-frost" : "border-line bg-white/5 text-steel hover:text-frost"
              }`}
            >
              {e.label}
            </button>
          ))}
        </nav>

        <section className="rounded-2xl border border-line bg-panel/80 shadow-command">
          <header className="flex flex-wrap items-center gap-3 border-b border-line px-5 py-3">
            <h2 className="text-sm font-semibold uppercase tracking-wide text-frost">{entity.label}</h2>
            <span className="rounded-full border border-line bg-white/5 px-2 py-0.5 text-xs text-steel">{items.length}</span>
            <div className="ml-auto flex gap-2">
              {entity.create ? (
                <button type="button" onClick={runCreate} className="inline-flex items-center gap-1.5 rounded-lg border border-signal/50 bg-signal/15 px-3 py-1.5 text-xs font-semibold text-frost transition hover:bg-signal/25">
                  <Plus aria-hidden="true" className="h-3.5 w-3.5" /> {entity.create.label}
                </button>
              ) : null}
              <button type="button" onClick={() => void refresh()} className="inline-flex items-center gap-1.5 rounded-lg border border-line bg-white/5 px-3 py-1.5 text-xs font-semibold text-steel transition hover:text-frost">
                <RefreshCw aria-hidden="true" className="h-3.5 w-3.5" /> Refresh
              </button>
            </div>
          </header>

          {entity.note ? <p className="border-b border-line px-5 py-2 text-xs text-steel">{entity.note}</p> : null}

          <div className="overflow-x-auto scrollbar-thin">
            {loading ? (
              <p className="px-5 py-6 text-sm text-steel">Loading…</p>
            ) : error ? (
              <p className="px-5 py-6 text-sm text-amber">{error}</p>
            ) : items.length === 0 ? (
              <p className="px-5 py-6 text-sm text-steel">No records.</p>
            ) : (
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-line text-xs uppercase tracking-wide text-steel">
                    {entity.columns.map((c) => (
                      <th key={c} className="px-5 py-2 font-semibold">{c.replace(/_/g, " ")}</th>
                    ))}
                    {entity.rowActions ? <th className="px-5 py-2 font-semibold">actions</th> : null}
                  </tr>
                </thead>
                <tbody>
                  {items.map((row, i) => (
                    <tr key={id(row, entity.idField) || i} className="border-b border-line/60 hover:bg-white/[0.03]">
                      {entity.columns.map((c) => (
                        <td key={c} className="px-5 py-2 align-top text-frost/90">{renderCell(row[c])}</td>
                      ))}
                      {entity.rowActions ? (
                        <td className="px-5 py-2">
                          <div className="flex flex-wrap gap-1.5">
                            {entity.rowActions.map((a) => (
                              <button key={a.label} type="button" onClick={() => runRowAction(a, row)} className={`rounded-md border px-2 py-1 text-xs font-semibold text-frost transition ${buttonClass(a.tone)}`}>
                                {a.label}
                              </button>
                            ))}
                          </div>
                        </td>
                      ) : null}
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </section>

        {result ? (
          <section className={`mt-5 rounded-2xl border p-4 ${result.ok ? "border-signal/40 bg-signal/8" : "border-amber/50 bg-amber/10"}`}>
            <div className="flex items-center gap-2 text-sm font-semibold text-frost">
              <span className={`rounded-full px-2 py-0.5 text-xs ${result.ok ? "bg-signal/20" : "bg-amber/20 text-amber"}`}>
                {result.ok ? "OK" : `HTTP ${result.status}`}
              </span>
              {result.label}
            </div>
            <pre className="mt-2 max-h-64 overflow-auto scrollbar-thin rounded-lg bg-black/30 p-3 text-xs text-steel/90">
              {JSON.stringify(result.body, null, 2)}
            </pre>
          </section>
        ) : null}
      </main>

      {form ? (
        <div className="fixed inset-0 z-40 flex items-center justify-center bg-black/60 p-4" role="dialog" aria-modal="true">
          <div className="w-full max-w-md rounded-2xl border border-line bg-panel p-5 shadow-command">
            <h3 className="mb-4 text-sm font-semibold uppercase tracking-wide text-frost">{form.title}</h3>
            <div className="space-y-3">
              {form.fields.map((f) => (
                <label key={f.name} className="block text-xs text-steel">
                  {(f.label ?? f.name).replace(/_/g, " ")}
                  <input
                    type={f.type === "number" ? "number" : "text"}
                    value={formValues[f.name] ?? ""}
                    onChange={(e) => setFormValues((v) => ({ ...v, [f.name]: e.target.value }))}
                    className="mt-1 w-full rounded-lg border border-line bg-ink/60 px-3 py-2 text-sm text-frost outline-none focus:border-signal/60"
                  />
                </label>
              ))}
            </div>
            <div className="mt-5 flex justify-end gap-2">
              <button type="button" onClick={() => setForm(null)} className="rounded-lg border border-line bg-white/5 px-3 py-2 text-xs font-semibold text-steel hover:text-frost">Cancel</button>
              <button type="button" onClick={() => form.submit(formValues)} className="rounded-lg border border-signal/50 bg-signal/15 px-3 py-2 text-xs font-semibold text-frost hover:bg-signal/25">Submit</button>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
}

function coerce(fields: FieldDef[], vals: Record<string, string>): Record<string, unknown> {
  const out: Record<string, unknown> = {};
  for (const f of fields) {
    const raw = vals[f.name] ?? "";
    out[f.name] = f.type === "number" ? Number(raw) : raw;
  }
  return out;
}

function buildError(error: unknown): string {
  const apiError = error as ApiError;
  if (apiError?.detail) return typeof apiError.detail === "string" ? apiError.detail : JSON.stringify(apiError.detail);
  if (error instanceof Error) return error.message;
  return "Unexpected error.";
}
