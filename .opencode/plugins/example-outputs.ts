import { spawn } from "node:child_process"
import { readdir } from "node:fs/promises"
import { join, resolve } from "node:path"
import { Plugin } from "@opencode/plugin"

interface ExampleResult {
  name: string
  exitCode: number
  firstLine: string
}

interface RunResult {
  stdout: string
  exitCode: number
}

function runSloperator(file: string, cwd: string, signal?: AbortSignal): Promise<RunResult> {
  return new Promise((resolvePromise, reject) => {
    const child = spawn("uv", ["run", "--no-active", "sloperator.py", file], {
      cwd,
      signal,
      env: process.env,
    })

    let stdout = ""

    child.stdout.setEncoding("utf8")
    child.stdout.on("data", (chunk: string) => {
      stdout += chunk
    })
    child.on("error", (error) => {
      if (signal?.aborted) {
        reject(error)
        return
      }
      resolvePromise({ stdout, exitCode: 127 })
    })
    child.on("close", (code) => {
      resolvePromise({ stdout, exitCode: code ?? -1 })
    })
  })
}

export default Plugin.define({
  id: "sloperator.example-output",
  async setup(ctx) {
    const root = ctx.location.project.directory

    await ctx.tool.transform((tools) => {
      tools.add({
        name: "example_outputs",
        description:
          "Run every program in examples/ and return each file's name, exit code, and first output line.",
        input: {
          type: "object",
          properties: {},
          additionalProperties: false,
        },
        output: {
          type: "object",
          properties: {
            examples: {
              type: "array",
              items: {
                type: "object",
                properties: {
                  name: { type: "string" },
                  exitCode: { type: "number" },
                  firstLine: { type: "string" },
                },
                required: ["name", "exitCode", "firstLine"],
                additionalProperties: false,
              },
            },
          },
          required: ["examples"],
          additionalProperties: false,
        },
        options: { codemode: false },
        execute: async (_input, context) => {
          const directory = join(root, "examples")
          const names = (await readdir(directory)).filter((name) => name.endsWith(".slop")).sort()
          const signal = (context as { readonly signal?: AbortSignal }).signal

          const examples: ExampleResult[] = []
          for (const name of names) {
            const result = await runSloperator(resolve(directory, name), root, signal)
            examples.push({
              name,
              exitCode: result.exitCode,
              firstLine: result.stdout.split(/\r?\n/)[0] ?? "",
            })
          }

          return {
            output: { examples },
            content: JSON.stringify({ examples }, null, 2),
          }
        },
      })
    })
  },
})
