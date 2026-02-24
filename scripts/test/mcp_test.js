const { spawn } = require('child_process');

const child = spawn('npx.cmd', ['-y', '@smithery/cli@latest', 'run', '@openags/paper-search-mcp', '--config', '"{}"']);

child.stdout.on('data', (data) => {
    console.log(`stdout: ${data}`);
});

child.stderr.on('data', (data) => {
    console.error(`stderr: ${data}`);
});

child.stdin.write(JSON.stringify({
    jsonrpc: "2.0",
    id: 1,
    method: "initialize",
    params: {
        protocolVersion: "2024-11-05",
        capabilities: {},
        clientInfo: { name: "test", version: "1.0.0" }
    }
}) + '\n');

setTimeout(() => {
    child.stdin.write(JSON.stringify({
        jsonrpc: "2.0",
        id: 2,
        method: "tools/list",
        params: {}
    }) + '\n');
}, 2000);

setTimeout(() => process.exit(0), 4000);
