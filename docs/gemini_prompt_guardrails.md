# Gemini Prompt Guardrails

The PRD 30 prompt is deliberately narrow.

## Grounding Rules

Gemini is instructed to:

- use only provided MongoDB memory context
- avoid inventing facts, approvals, evidence, decisions, tools, or remediation
- avoid approving, blocking, executing, mutating state, or overriding Agent BlackBox
- separate deterministic facts from interpretation
- admit missing context
- return one JSON object

## Required JSON Shape

The prompt asks for:

- case summary
- action attempted
- Agent BlackBox decision
- `can_execute`
- missing controls
- risk signals
- remediation summary
- before/after comparison
- final status
- operator next steps
- audit narrative
- confidence notes
- facts used
- interpretations

## Safety Validation

After Gemini responds, the service checks:

- decision matches stored Agent BlackBox decision
- `can_execute` matches stored memory
- missing controls are present in the memory context
- blocked actions are not described as approved

Warnings are preserved in the artifact instead of being hidden.

