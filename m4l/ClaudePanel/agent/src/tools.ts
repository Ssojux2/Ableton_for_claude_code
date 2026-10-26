import { SKILL_NAMES } from "./skills";

/** A tool as listed by MCP tools/list. */
export interface ToolInfo {
  name: string;
  description?: string;
  inputSchema: Record<string, unknown>;
  annotations?: { readOnlyHint?: boolean; destructiveHint?: boolean; [k: string]: unknown } | null;
}

/** Claude Messages API tool definition (name, description, input_schema, cache_control). */
export interface ClaudeTool {
  name: string;
  description: string;
  input_schema: Record<string, unknown>;
  cache_control?: { type: "ephemeral" };
}

export const READ_SKILL: ToolInfo = {
  name: "read_skill",
  description:
    "Read one of the bundled Ableton_CC skill documents (templates, theory, device recipes, mixing guide). " +
    "Use it before composing, sound design or mixing work. Read-only, runs inside the panel.",
  inputSchema: {
    type: "object",
    properties: { name: { type: "string", enum: SKILL_NAMES, description: "Skill name" } },
    required: ["name"],
    additionalProperties: false,
  },
  annotations: { readOnlyHint: true },
};

export const LOCAL_TOOLS: ToolInfo[] = [READ_SKILL];

const byName = (a: { name: string }, b: { name: string }) => (a.name < b.name ? -1 : a.name > b.name ? 1 : 0);

/**
 * MCP tools -> Claude tools. Sorted by name so the serialized prefix is stable (prompt caching),
 * with cache_control on the last entry. Tools named in `exclude` are left out.
 */
export function toClaudeTools(mcpTools: ToolInfo[], localTools: ToolInfo[] = LOCAL_TOOLS, exclude: Iterable<string> = []): ClaudeTool[] {
  const skip = new Set(exclude);
  const seen = new Set<string>();
  const out: ClaudeTool[] = [];
  for (const t of [...mcpTools, ...localTools].sort(byName)) {
    if (skip.has(t.name) || seen.has(t.name)) continue;
    seen.add(t.name);
    const schema = t.inputSchema && typeof t.inputSchema === "object" ? t.inputSchema : {};
    out.push({
      name: t.name,
      description: t.description ?? "",
      input_schema: { type: "object", ...schema },
    });
  }
  if (out.length) out[out.length - 1] = { ...out[out.length - 1], cache_control: { type: "ephemeral" } };
  return out;
}
