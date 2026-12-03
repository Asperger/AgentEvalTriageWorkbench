from ..models.eval_result import FailureMode

MITIGATIONS = {
    FailureMode.RETRIEVAL_MISS: "Improve corpus coverage, chunk boundaries, and retrieval ranking.",
    FailureMode.CONTEXT_TRUNCATION: "Reduce chunk size or increase context capacity; prioritize relevant spans.",
    FailureMode.TOOL_ARG_ERROR: "Add argument schemas, examples, and tool-call validation.",
    FailureMode.INSTRUCTION_DRIFT: "Pin system instructions and add prompt-invariance tests.",
    FailureMode.AMBIGUOUS_SPEC: "Clarify the case contract and add missing-field checks.",
    FailureMode.SCHEMA_ERROR: "Validate output against the target schema before returning.",
    FailureMode.LATENCY_BUDGET: "Profile stages and remove redundant calls or processing.",
    FailureMode.COST_BUDGET: "Use cheaper models where quality is maintained or cap context.",
    FailureMode.UNKNOWN: "Add stronger assertions and inspect trace spans.",
}


def generate_playbook(failure_modes: list[FailureMode]) -> str:
    lines = ["# RAG and Agent Failure Mitigation Playbook", ""]
    for mode in dict.fromkeys(failure_modes):
        lines += [f"## {mode.value}", "", MITIGATIONS.get(mode, "Inspect failing traces and reproduce the case."), ""]
    return "\n".join(lines)
