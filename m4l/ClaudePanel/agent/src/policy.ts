import policyJson from "../../policy.json";

export type ToolKind = "read" | "write" | "confirm";

export interface Policy {
  confirm: string[];
}

export interface AnnotatedTool {
  name: string;
  annotations?: { readOnlyHint?: boolean; destructiveHint?: boolean } | null;
}

export const POLICY: Policy = { confirm: [...(policyJson as Policy).confirm] };

/**
 * read: free. confirm: needs the panel's confirm button. write: free unless "confirm all writes".
 * The confirm list (= .claude/settings.json "ask") and destructiveHint win over readOnlyHint,
 * so a mislabelled tool can never skip confirmation.
 */
export function classify(tool: AnnotatedTool, policy: Policy = POLICY): ToolKind {
  if (policy.confirm.includes(tool.name) || tool.annotations?.destructiveHint === true) return "confirm";
  if (tool.annotations?.readOnlyHint === true) return "read";
  return "write";
}
