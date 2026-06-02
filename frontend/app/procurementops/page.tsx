import { GovernanceConsole } from "../../components/procurementops/GovernanceConsole";

export const metadata = {
  title: "ProcurementOps Governance Console",
  description: "Governed procurement actions with MongoDB memory and Gemini semantic explanation."
};

export default function ProcurementOpsPage() {
  return <GovernanceConsole />;
}
