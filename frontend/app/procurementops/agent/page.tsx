import { AgentConsole } from "../../../components/procurementops/AgentConsole";

export const metadata = {
  title: "Procurement Agent Console",
  description:
    "Give the Gemini + ADK procurement agent a task — it acts through governed MCP tools under Agent BlackBox."
};

export default function ProcurementAgentPage() {
  return <AgentConsole />;
}
