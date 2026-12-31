import { afterEach, test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { agentReleaseTags, nextAgentTag, previousAgentTag } from "./agent-release-tags.mjs";

function git(repo, args) {
  return execFileSync("git", args, { cwd: repo, encoding: "utf8" }).trim();
}

function createRepository() {
  const repo = mkdtempSync(join(tmpdir(), "dbx-agent-tags-"));
  git(repo, ["init", "--initial-branch=main"]);
  git(repo, ["config", "commit.gpgsign", "false"]);
  git(repo, ["config", "user.name", "DBX Test"]);
  git(repo, ["config", "user.email", "dbx-test@example.com"]);
  writeFileSync(join(repo, "README.md"), "# test\n");
  git(repo, ["add", "."]);
  git(repo, ["commit", "--no-gpg-sign", "-m", "init"]);
  return repo;
}

const repos = [];
afterEach(() => {
  while (repos.length) rmSync(repos.pop(), { recursive: true, force: true });
});

test("nextAgentTag bumps the newest agents-v tag by patch", () => {
  const repo = createRepository();
  repos.push(repo);
  git(repo, ["tag", "agents-v0.2.170"]);
  git(repo, ["tag", "agents-v0.2.171"]);
  const prev = process.cwd();
  process.chdir(repo);
  try {
    assert.equal(nextAgentTag(), "agents-v0.2.172");
  } finally {
    process.chdir(prev);
  }
});

test("nextAgentTag throws when no agents-v tag exists", () => {
  const repo = createRepository();
  repos.push(repo);
  const prev = process.cwd();
  process.chdir(repo);
  try {
    assert.throws(() => nextAgentTag(), /No previous agents-v tag found/);
  } finally {
    process.chdir(prev);
  }
});

test("agentReleaseTags filters non-semver agents tags", () => {
  const repo = createRepository();
  repos.push(repo);
  git(repo, ["tag", "agents-v0.2.171"]);
  git(repo, ["tag", "agents-v0.2"]);
  git(repo, ["tag", "agents-latest"]);
  const prev = process.cwd();
  process.chdir(repo);
  try {
    assert.deepEqual(agentReleaseTags(), ["agents-v0.2.171"]);
  } finally {
    process.chdir(prev);
  }
});

test("previousAgentTag refuses a non-newest current tag", () => {
  const repo = createRepository();
  repos.push(repo);
  git(repo, ["tag", "agents-v0.2.170"]);
  git(repo, ["tag", "agents-v0.2.171"]);
  const prev = process.cwd();
  process.chdir(repo);
  try {
    assert.throws(() => previousAgentTag("agents-v0.2.170"), /Refusing to publish/);
  } finally {
    process.chdir(prev);
  }
});
