// The project skills are bundled into agent.js (docs/design/phase-5.md 4.1). Of ableton-instruments only SKILL.md
// is bundled: the device guides themselves are read with the device_catalog tool
// (docs/design/phase-7-device-guides.md 4).
import beatSketch from "../../../../.claude/skills/beat-sketch/SKILL.md";
import mixCheck from "../../../../.claude/skills/mix-check/SKILL.md";
import arrangeSong from "../../../../.claude/skills/arrange-song/SKILL.md";
import abletonCompose from "../../../../.claude/skills/ableton-compose/SKILL.md";
import abletonSoundDesign from "../../../../.claude/skills/ableton-sound-design/SKILL.md";
import abletonInstruments from "../../../../.claude/skills/ableton-instruments/SKILL.md";
import abletonMix from "../../../../.claude/skills/ableton-mix/SKILL.md";

/** Procedure skills: inlined in the system prompt. */
export const PROCEDURE_SKILLS = ["beat-sketch", "mix-check", "arrange-song"] as const;
/** Knowledge skills: read on demand with read_skill. */
export const KNOWLEDGE_SKILLS = ["ableton-compose", "ableton-sound-design", "ableton-instruments", "ableton-mix"] as const;

export const SKILLS: Readonly<Record<string, string>> = {
  "beat-sketch": beatSketch,
  "mix-check": mixCheck,
  "arrange-song": arrangeSong,
  "ableton-compose": abletonCompose,
  "ableton-sound-design": abletonSoundDesign,
  "ableton-instruments": abletonInstruments,
  "ableton-mix": abletonMix,
};

export const SKILL_NAMES: string[] = [...PROCEDURE_SKILLS, ...KNOWLEDGE_SKILLS];

export function readSkill(name: unknown): { text: string; isError: boolean } {
  if (typeof name === "string" && Object.prototype.hasOwnProperty.call(SKILLS, name)) {
    return { text: SKILLS[name], isError: false };
  }
  return { text: `Unknown skill ${JSON.stringify(name)}. Known: ${SKILL_NAMES.join(", ")}`, isError: true };
}
