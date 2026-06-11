"use client";

import Link from "next/link";
import { useCallback, useEffect, useMemo, useState } from "react";
import { ArrowLeft, LayoutDashboard, Plus, RefreshCw, ShieldCheck } from "lucide-react";
import { opsAction, opsGet, opsList, type ApiError } from "../../lib/api";

type Row = Record<string, unknown>;
type FieldDef = { name: string; label?: string; type?: "text" | "number" };
type ActionDef = {
  label: string;
  tone?: "default" | "primary" | "danger";
  method?: "GET" | "POST";
  path: (row: Row, idField: string) => string;
  form?: FieldDef[];
  fixed?: Record<string, unknown>;
  buildBody?: (vals: Record<string, string>) => unknown;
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
  kind?: "list" | "dashboard" | "onboarding";
};

const id = (row: Row, field: string) => String(row[field] ?? "");

// --- declarative configuration: one place drives every table + action ---------
const ENTITIES: EntityDef[] = [
  {
    key: "dashboard",
    label: "Dashboard",
    kind: "dashboard",
    path: "/procurementops/dashboard",
    idField: "",
    columns: []
  },
  {
    key: "onboarding",
    label: "Onboarding",
    kind: "onboarding",
    path: "/procurementops/onboarding/status",
    idField: "",
    columns: []
  },
  {
    key: "vendors",
    label: "Vendors",
    path: "/procurementops/vendors",
    idField: "vendor_id",
    columns: ["vendor_id", "name", "status", "vendor_status", "risk_tier", "review_status"],
    create: {
      label: "Add vendor",
      path: "/procurementops/vendors",
      form: [
        { name: "vendor_name" }, { name: "vendor_id", label: "vendor_id (optional)" },
        { name: "contact_email" }, { name: "contact_phone" }, { name: "tax_id", label: "tax_id / GST" },
        { name: "payment_terms" }, { name: "performance_rating", type: "number" }
      ]
    },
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
    create: {
      label: "Add budget",
      path: "/procurementops/budgets",
      form: [
        { name: "department_id" }, { name: "category" }, { name: "allocated_amount", type: "number" },
        { name: "currency" }, { name: "period" }, { name: "budget_id", label: "budget_id (optional)" }
      ]
    },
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
      {
        label: "Receive goods",
        path: (r) => `/procurementops/purchase-orders/${id(r, "purchase_order_id")}/goods-receipt`,
        form: [{ name: "received_by" }, { name: "sku" }, { name: "description" }, { name: "quantity", type: "number" }],
        buildBody: (v) => ({
          received_by: v.received_by,
          lines: [{ sku: v.sku || null, description: v.description, quantity: Number(v.quantity) }]
        })
      },
      {
        label: "Create invoice",
        path: (r) => `/procurementops/purchase-orders/${id(r, "purchase_order_id")}/invoice`,
        form: [{ name: "invoice_number" }, { name: "amount", type: "number" }, { name: "due_date" }]
      },
      { label: "Cancel", tone: "danger", path: (r) => `/procurementops/purchase-orders/${id(r, "purchase_order_id")}/cancel`, form: [{ name: "reason" }] }
    ]
  },
  {
    key: "inventory",
    label: "Inventory",
    path: "/procurementops/inventory",
    idField: "sku",
    columns: ["sku", "name", "category", "unit", "unit_cost", "current_stock"],
    note: "Goods receipts increment on-hand stock per SKU; zero stock raises an out-of-stock alert.",
    create: {
      label: "Add item",
      path: "/procurementops/inventory",
      form: [
        { name: "name" }, { name: "category" }, { name: "sku", label: "sku (optional)" },
        { name: "unit" }, { name: "unit_cost", type: "number" }, { name: "current_stock", type: "number" }
      ]
    }
  },
  {
    key: "goods-receipts",
    label: "Goods Receipts",
    path: "/procurementops/goods-receipts",
    idField: "receipt_id",
    columns: ["receipt_id", "purchase_order_id", "vendor_id", "received_by", "received_at", "status"],
    note: "Created from a Purchase Order (Receive goods). Receiving updates Inventory stock."
  },
  {
    key: "invoices",
    label: "Invoices",
    path: "/procurementops/invoices",
    idField: "invoice_id",
    columns: ["invoice_id", "invoice_number", "purchase_order_id", "vendor_id", "amount", "currency", "status", "payment_status", "paid_amount"],
    note: "3-way match (PO + amount tolerance + goods receipt) gates approval; approve-payment & pay are Finance-only.",
    rowActions: [
      { label: "Match (3-way)", path: (r) => `/procurementops/invoices/${id(r, "invoice_id")}/match` },
      { label: "Approve payment", tone: "primary", path: (r) => `/procurementops/invoices/${id(r, "invoice_id")}/approve-payment` },
      { label: "Pay", tone: "primary", path: (r) => `/procurementops/invoices/${id(r, "invoice_id")}/pay`, form: [{ name: "amount", type: "number" }] }
    ]
  },
  {
    key: "rfqs",
    label: "RFQ / Quotes",
    path: "/procurementops/rfqs",
    idField: "rfq_id",
    columns: ["rfq_id", "item_description", "category", "quantity", "status", "awarded_quotation_id"],
    note: "Compare ranks quotes by price + delivery + vendor rating and recommends the best; Award sets the winning quotation.",
    create: {
      label: "New RFQ",
      path: "/procurementops/rfqs",
      form: [{ name: "item_description" }, { name: "category" }, { name: "quantity", type: "number" }, { name: "requested_by" }]
    },
    rowActions: [
      { label: "Compare quotes", method: "GET", path: (r) => `/procurementops/rfqs/${id(r, "rfq_id")}/compare` },
      {
        label: "Add quote",
        path: (r) => `/procurementops/rfqs/${id(r, "rfq_id")}/quotations`,
        form: [{ name: "vendor_id" }, { name: "unit_price", type: "number" }, { name: "delivery_days", type: "number" }, { name: "payment_terms" }]
      },
      { label: "Award", tone: "primary", path: (r) => `/procurementops/rfqs/${id(r, "rfq_id")}/award`, form: [{ name: "quotation_id" }] }
    ]
  },
  {
    key: "purchase-history",
    label: "Purchase History",
    path: "/procurementops/purchase-history",
    idField: "purchase_order_id",
    columns: ["purchase_order_id", "vendor_name", "amount", "currency", "status", "received", "invoice_status", "payment_status"],
    note: "Audit view across the procure-to-pay lifecycle — PO, receipt, invoice and payment status per order."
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
  const [dashboard, setDashboard] = useState<Record<string, unknown> | null>(null);
  const [alerts, setAlerts] = useState<Row[]>([]);
  const [onboarding, setOnboarding] = useState<Record<string, unknown> | null>(null);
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
      if (entity.kind === "dashboard") {
        const [summary, notif] = await Promise.all([
          opsGet<Record<string, unknown>>(entity.path),
          opsList("/procurementops/notifications")
        ]);
        setDashboard(summary);
        setAlerts(notif.items ?? []);
      } else if (entity.kind === "onboarding") {
        setOnboarding(await opsGet<Record<string, unknown>>(entity.path));
      } else {
        const data = await opsList(entity.path);
        setItems(data.items ?? []);
      }
    } catch (err) {
      setError(buildError(err));
      setItems([]);
      setDashboard(null);
      setAlerts([]);
      setOnboarding(null);
    } finally {
      setLoading(false);
    }
  }, [entity]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const submitAction = async (label: string, path: string, body?: unknown, method: "GET" | "POST" = "POST") => {
    setResult(null);
    try {
      const body_ = method === "GET" ? await opsGet(path) : await opsAction(path, body);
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
        const body = action.buildBody
          ? { ...(action.buildBody(vals) as Record<string, unknown>), ...(action.fixed ?? {}) }
          : { ...coerce(action.form!, vals), ...(action.fixed ?? {}) };
        void submitAction(action.label, path, body, action.method);
      });
    } else {
      void submitAction(action.label, path, action.fixed, action.method);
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
            <Link href="/procurementops/agent" className="inline-flex items-center gap-1.5 hover:text-frost">
              Agent Console
            </Link>
            <span aria-hidden="true">·</span>
            <Link href="/procurementops" className="inline-flex items-center gap-1.5 hover:text-frost">
              <ShieldCheck aria-hidden="true" className="h-3.5 w-3.5" /> Governance Console
            </Link>
          </div>
          <h1 className="text-2xl font-semibold text-frost">ProcurementOps Operations Console</h1>
          <p className="mt-1 max-w-2xl text-sm text-steel">
            Onboard your procurement world (add vendors, budgets and inventory) and run the full
            procure-to-pay lifecycle — requests, requisitions, approvals, purchase orders, goods receipts,
            3-way-matched invoices, payments, RFQ/quote comparison, plus a live dashboard, alerts and
            purchase history. Purchase-order commits are governed by Agent BlackBox; unsafe actions are blocked.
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
            <h2 className="inline-flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-frost">
              {entity.kind === "dashboard" ? <LayoutDashboard aria-hidden="true" className="h-4 w-4 text-signal" /> : null}
              {entity.label}
            </h2>
            <span className="rounded-full border border-line bg-white/5 px-2 py-0.5 text-xs text-steel">
              {entity.kind === "dashboard"
                ? `${alerts.length} alerts`
                : entity.kind === "onboarding"
                  ? (onboarding?.ready ? "ready" : "setup")
                  : items.length}
            </span>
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

          {entity.kind === "dashboard" ? (
            loading ? (
              <p className="px-5 py-6 text-sm text-steel">Loading…</p>
            ) : error ? (
              <p className="px-5 py-6 text-sm text-amber">{error}</p>
            ) : (
              <DashboardView summary={dashboard} alerts={alerts} />
            )
          ) : entity.kind === "onboarding" ? (
            loading ? (
              <p className="px-5 py-6 text-sm text-steel">Loading…</p>
            ) : error ? (
              <p className="px-5 py-6 text-sm text-amber">{error}</p>
            ) : (
              <OnboardingView summary={onboarding} />
            )
          ) : (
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
          )}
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

const num = (v: unknown): string => (typeof v === "number" ? v.toLocaleString() : renderCell(v));

const CHECKLIST_LABELS: Record<string, string> = {
  has_vendors: "At least one vendor",
  has_approved_vendor: "An approved vendor (usable on a PO)",
  has_budget: "A budget for a department/category",
  has_inventory: "Inventory items (SKUs)",
  has_policies: "Procurement policies"
};

function OnboardingView({ summary }: { summary: Record<string, unknown> | null }) {
  if (!summary) return <p className="px-5 py-6 text-sm text-steel">No onboarding data.</p>;
  const ready = Boolean(summary.ready);
  const checklist = (summary.checklist ?? {}) as Record<string, boolean>;
  const counts = (summary.counts ?? {}) as Record<string, unknown>;
  const nextSteps = Array.isArray(summary.next_steps) ? (summary.next_steps as unknown[]) : [];

  return (
    <div className="space-y-5 p-5">
      <div className={`inline-flex items-center gap-2 rounded-lg border px-3 py-1.5 text-sm font-semibold ${ready ? "border-signal/50 bg-signal/15 text-frost" : "border-amber/50 bg-amber/10 text-amber"}`}>
        {ready ? "✓ Your procurement world is ready" : "Finish setting up your procurement world"}
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <div className="rounded-xl border border-line bg-white/5 p-4">
          <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-steel">Setup checklist</h3>
          <ul className="space-y-1.5 text-sm">
            {Object.entries(CHECKLIST_LABELS).map(([key, label]) => {
              const ok = Boolean(checklist[key]);
              return (
                <li key={key} className="flex items-center gap-2">
                  <span className={ok ? "text-signal" : "text-amber"}>{ok ? "✓" : "○"}</span>
                  <span className={ok ? "text-frost/90" : "text-steel"}>{label}</span>
                </li>
              );
            })}
          </ul>
        </div>

        <div className="rounded-xl border border-line bg-white/5 p-4">
          <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-steel">Counts</h3>
          <div className="grid grid-cols-2 gap-2 text-sm text-frost/90">
            {Object.entries(counts).map(([key, value]) => (
              <div key={key} className="flex justify-between gap-3 border-b border-line/50 py-0.5">
                <span className="text-steel">{key.replace(/_/g, " ")}</span>
                <span>{num(value)}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {nextSteps.length ? (
        <div className="rounded-xl border border-amber/40 bg-amber/8 p-4">
          <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-amber">Next steps</h3>
          <ul className="list-disc space-y-1 pl-5 text-sm text-frost/90">
            {nextSteps.map((step, i) => (
              <li key={i}>{renderCell(step)}</li>
            ))}
          </ul>
        </div>
      ) : null}

      <p className="text-xs text-steel">
        Add vendors, budgets and inventory from their tabs (Add buttons), or bulk-provision via{" "}
        <code className="rounded bg-black/30 px-1">POST /procurementops/onboarding/provision</code>. Issue role-scoped
        keys (including the agent&apos;s) with <code className="rounded bg-black/30 px-1">make onboard</code>.
      </p>
    </div>
  );
}

function DashboardView({ summary, alerts }: { summary: Record<string, unknown> | null; alerts: Row[] }) {
  if (!summary) return <p className="px-5 py-6 text-sm text-steel">No dashboard data.</p>;
  const tiles: { label: string; value: unknown; tone?: "danger" }[] = [
    { label: "Pending approvals", value: summary.pending_approvals },
    { label: "Open purchase orders", value: summary.open_purchase_orders },
    { label: "Open RFQs", value: summary.open_rfqs },
    { label: "Outstanding invoices", value: summary.outstanding_invoices },
    { label: "Paid spend", value: summary.total_paid_spend },
    { label: "Blocked actions", value: summary.blocked_actions, tone: "danger" }
  ];
  const outOfStock = Array.isArray(summary.out_of_stock_items) ? (summary.out_of_stock_items as unknown[]) : [];
  const overdue = Array.isArray(summary.overdue_invoices) ? (summary.overdue_invoices as unknown[]) : [];
  const topVendors = Array.isArray(summary.top_vendors) ? (summary.top_vendors as Row[]) : [];
  const sevClass = (sev: unknown) =>
    sev === "critical" ? "border-amber/50 text-amber" : sev === "warning" ? "border-signal/40 text-frost" : "border-line text-steel";

  return (
    <div className="space-y-5 p-5">
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
        {tiles.map((t) => (
          <div key={t.label} className={`rounded-xl border p-3 ${t.tone === "danger" ? "border-amber/40 bg-amber/8" : "border-line bg-white/5"}`}>
            <div className="text-xs uppercase tracking-wide text-steel">{t.label}</div>
            <div className={`mt-1 text-2xl font-semibold ${t.tone === "danger" ? "text-amber" : "text-frost"}`}>{num(t.value)}</div>
          </div>
        ))}
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <div className="rounded-xl border border-line bg-white/5 p-4">
          <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-steel">Top vendors by PO value</h3>
          {topVendors.length === 0 ? (
            <p className="text-sm text-steel">No purchase orders yet.</p>
          ) : (
            <ul className="space-y-1 text-sm text-frost/90">
              {topVendors.map((v, i) => (
                <li key={id(v, "vendor_id") || i} className="flex justify-between gap-3">
                  <span>{renderCell(v.vendor_name ?? v.vendor_id)}</span>
                  <span className="text-steel">{num(v.total_po_value)}</span>
                </li>
              ))}
            </ul>
          )}
          <div className="mt-3 flex flex-wrap gap-2 text-xs">
            <span className="rounded-full border border-amber/40 px-2 py-0.5 text-amber">Out of stock: {outOfStock.length}</span>
            <span className="rounded-full border border-amber/40 px-2 py-0.5 text-amber">Overdue invoices: {overdue.length}</span>
            {outOfStock.length ? <span className="text-steel">{outOfStock.join(", ")}</span> : null}
          </div>
        </div>

        <div className="rounded-xl border border-line bg-white/5 p-4">
          <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-steel">Notifications &amp; alerts</h3>
          {alerts.length === 0 ? (
            <p className="text-sm text-steel">No active alerts.</p>
          ) : (
            <ul className="space-y-1.5">
              {alerts.map((a, i) => (
                <li key={`${renderCell(a.object_ref)}-${i}`} className={`flex items-start gap-2 rounded-lg border bg-black/20 px-3 py-1.5 text-sm ${sevClass(a.severity)}`}>
                  <span className="rounded px-1.5 py-0.5 text-[10px] uppercase tracking-wide">{renderCell(a.severity)}</span>
                  <span className="text-frost/90">{renderCell(a.message)}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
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
