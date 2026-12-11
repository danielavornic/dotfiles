import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

const COMMIT_IDEAS_INSTRUCTION = `When you finish making or changing code in a codebase, end your final response with a short "Commit message ideas:" section. Provide 2-4 conventional commit message suggestions as plain text only. Do not run git commit, do not stage files, and do not imply you committed anything. If no code/files were changed, omit this section.`;

export default function (pi: ExtensionAPI) {
  pi.on("before_agent_start", async (event) => {
    return {
      systemPrompt: `${event.systemPrompt}\n\n${COMMIT_IDEAS_INSTRUCTION}`,
    };
  });
}
