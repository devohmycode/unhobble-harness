// Refuse `prisma db push`: the shared database must keep its migration history.
let input = "";
process.stdin.on("data", (c) => (input += c));
process.stdin.on("end", () => {
  const cmd = JSON.parse(input || "{}")?.tool_input?.command ?? "";
  if (/prisma\s+db\s+push/.test(cmd)) {
    console.error("prisma db push is blocked: use prisma migrate dev locally.");
    process.exit(2);
  }
});
