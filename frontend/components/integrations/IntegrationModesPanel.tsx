import { Building2, CreditCard, PlugZap } from "lucide-react";
import type { IntegrationExampleResponse, IntegrationHealthResponse } from "../../lib/types";
import { SectionCard } from "../common/SectionCard";
import { StatusBadge } from "../common/StatusBadge";

type IntegrationModesPanelProps = {
  integrationHealth: IntegrationHealthResponse | null;
  odooExample: IntegrationExampleResponse | null;
  stripeExample: IntegrationExampleResponse | null;
};

export function IntegrationModesPanel({
  integrationHealth,
  odooExample,
  stripeExample
}: IntegrationModesPanelProps) {
  return (
    <SectionCard id="integrations" title="Integration Modes">
      <div className="mb-5 flex flex-wrap gap-2">
        <StatusBadge
          label={integrationHealth ? "Integration SDK available" : "Integration SDK unavailable"}
          tone={integrationHealth ? "available" : "offline"}
        />
        <StatusBadge label="No external calls" tone="neutral" />
        <StatusBadge label="SDK-ready examples" tone="review" />
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <ModeCard
          icon={Building2}
          title="Business Adapter Mode"
          systems="Odoo, SAP, Salesforce, Dynamics, ServiceNow, custom ERP"
          description="For workflow systems with objects, approvals, policies, and state. Adapters normalize business events into Agent BlackBox tool attempts."
          exampleTitle="Odoo-style approve_vendor_bill"
          exampleBody={odooExample?.description ?? "Example payload not loaded."}
        />
        <ModeCard
          icon={CreditCard}
          title="Tool Guardrail API Mode"
          systems="Stripe, Razorpay, Twilio, SendGrid, Gmail, Slack, GitHub"
          description="For direct API or tool calls. Your app asks Agent BlackBox before executing high-risk actions."
          exampleTitle="Stripe-style stripe_create_refund"
          exampleBody={stripeExample?.description ?? "Example payload not loaded."}
        />
      </div>
    </SectionCard>
  );
}

function ModeCard({
  icon: Icon,
  title,
  systems,
  description,
  exampleTitle,
  exampleBody
}: {
  icon: typeof PlugZap;
  title: string;
  systems: string;
  description: string;
  exampleTitle: string;
  exampleBody: string;
}) {
  return (
    <article className="rounded-lg border border-line bg-ink/55 p-5">
      <div className="mb-4 flex items-start gap-3">
        <div className="rounded-md border border-signal/30 bg-signal/10 p-2">
          <Icon className="h-5 w-5 text-signal" aria-hidden="true" />
        </div>
        <div>
          <h3 className="text-base font-semibold text-frost">{title}</h3>
          <p className="mt-1 text-xs uppercase text-steel">{systems}</p>
        </div>
      </div>
      <p className="text-sm leading-6 text-steel">{description}</p>
      <div className="mt-5 rounded-md border border-line bg-white/5 p-3">
        <div className="mb-2 flex flex-wrap gap-2">
          <StatusBadge label="Example only" tone="neutral" />
          <StatusBadge label="No external call" tone="neutral" />
        </div>
        <p className="text-sm font-semibold text-frost">{exampleTitle}</p>
        <p className="mt-2 text-xs leading-5 text-steel">{exampleBody}</p>
      </div>
    </article>
  );
}
