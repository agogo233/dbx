// Both the beta planner and the actual build must compare against the same
// version, even for lightweight tags whose creator date is the commit date.
import { execFileSync } from "node:child_process";

export function agentReleaseTags() {
  return execFileSync("git", ["tag", "--list", "agents-v*", "--sort=-version:refname"], { encoding: "utf8" })
    .split("\n")
    .filter((tag) => /^agents-v\d+\.\d+\.\d+$/.test(tag));
}

export function previousAgentTag(current) {
  const [latest, previous] = agentReleaseTags();
  if (latest !== current || !current) throw new Error(`Refusing to publish ${current}. Expected the newest agent tag ${latest}.`);
  return previous ?? "";
}

export function nextAgentTag() {
  const [latest] = agentReleaseTags();
  if (!latest) throw new Error("No previous agents-v tag found; pass version explicitly for the first release.");
  const match = /^agents-v(\d+)\.(\d+)\.(\d+)$/.exec(latest);
  if (!match) throw new Error(`Agent version '${latest}' is not a patchable semver version.`);
  return `agents-v${match[1]}.${match[2]}.${Number(match[3]) + 1}`;
}
