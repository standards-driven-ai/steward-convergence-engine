// The steward's threads across an OpenCode compaction (guideline:threads § Before Compaction).
//
// OpenCode's session hooks may edit a request's `system` parts before it is sent (OpenCode v2.4.4 source:
// packages/plugin/src/promise/session.ts § SessionHooks). Two are used:
// - `compaction`, as the summary request is built: the plugin adds the summary instructions
//   (`steward-threads hook opencode-compaction`). It sets no `result`, so the summary is still OpenCode's. It cannot
//   refuse a compaction.
// - `context`, on every model request: the plugin adds the session's steward state, its steward session UUIDs and
//   open threads (`steward-threads hook opencode-context`), so the session keeps them after a compaction whatever the
//   summary kept.
// For a session bound to no steward session both commands print nothing and the request is left as it was. In a
// repository whose environment has no steward, the plugin does nothing.
import { execFile } from "node:child_process"
import { readFileSync } from "node:fs"
import { join } from "node:path"

const HOOK = ["run", "--quiet", "--frozen", "steward-threads", "hook"]
const STEWARD_IN_LOCKFILE = 'name = "steward-convergence-engine"'
const UV_COMMAND_MISSING = "Failed to spawn" // uv's report that the locked environment has no such command
const TIMEOUT_MILLISECONDS = 60000

function hookText(directory, hook, sessionID) {
  return new Promise((resolve) => {
    const child = execFile("uv", HOOK.concat([hook]), { cwd: directory, timeout: TIMEOUT_MILLISECONDS }, (error, stdout, stderr) => {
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

    async function addSystemPart(event, hook) {
      const text = await hookText(directory, hook, event.sessionID)
      if (text) event.system.push({ type: "text", text, metadata: { source: "steward-threads" } })
    }

    await ctx.session.hook("compaction", (event) => addSystemPart(event, "opencode-compaction"))
    await ctx.session.hook("context", (event) => addSystemPart(event, "opencode-context"))
  },
}
