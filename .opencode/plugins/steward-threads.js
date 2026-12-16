// The steward's threads before an OpenCode compaction (guideline:threads § Before Compaction).
//
// OpenCode runs the `compaction` session hook as it builds the request that summarizes a session, with the request's
// `system` parts and `messages`; a hook that sets no `result` leaves the summary to the model, which then reads what the
// hook added (OpenCode v2.4.4 source: packages/plugin/src/promise/session.ts § SessionCompaction, and
// packages/core/src/session/compaction.ts). The hook cannot refuse a compaction. So this plugin adds one system part:
// the instructions `steward-threads hook opencode-compaction` prints, telling the summary to keep every ask not yet a
// thread, the steward session UUIDs and the open threads. For a session that used no steward session it prints
// nothing and the request is left as it was. In a repository whose environment has no steward, it does nothing.
import { execFile } from "node:child_process"
import { readFileSync } from "node:fs"
import { join } from "node:path"

const HOOK = ["run", "--quiet", "--frozen", "steward-threads", "hook", "opencode-compaction"]
const STEWARD_IN_LOCKFILE = 'name = "steward-convergence-engine"'
const UV_COMMAND_MISSING = "Failed to spawn" // uv's report that the locked environment has no such command
const TIMEOUT_MILLISECONDS = 60000

function instructions(directory, sessionID) {
  return new Promise((resolve) => {
    const child = execFile("uv", HOOK, { cwd: directory, timeout: TIMEOUT_MILLISECONDS }, (error, stdout, stderr) => {
      if (error) {
        if (!String(stderr).includes(UV_COMMAND_MISSING)) console.error("steward-threads: " + (stderr || error.message))
        resolve("")
        return
      }
      resolve(stdout.trim())
    })
    child.stdin.end(JSON.stringify({ session_id: sessionID }))
  })
}

function lockfileNamesTheSteward(directory) {
  try {
    return readFileSync(join(directory, "uv.lock"), "utf8").includes(STEWARD_IN_LOCKFILE)
  } catch (error) {
    return false
  }
}

export default {
  id: "steward-threads",
  async setup(ctx) {
    const directory = ctx.location.directory
    if (!lockfileNamesTheSteward(directory)) return

    await ctx.session.hook("compaction", async (event) => {
      const text = await instructions(directory, event.sessionID)
      if (text) event.system.push({ type: "text", text, metadata: { source: "steward-threads" } })
    })
  },
}
