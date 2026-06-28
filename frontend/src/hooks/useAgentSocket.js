import { useState, useEffect } from 'react';

export function useAgentSocket() {
  const [logs, setLogs] = useState([]);
  const [activeAgents, setActiveAgents] = useState([]);
  const [currentBuild, setCurrentBuild] = useState(null);

  useEffect(() => {
    let ws;
    try {
      ws = new WebSocket('ws://localhost:8000/ws/agent/');
      ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        if (data.type === 'log') setLogs((prev) => [...prev, data.message].slice(-30));
        if (data.type === 'agent_start') setActiveAgents((prev) => [...prev, data.agent]);
        if (data.type === 'agent_end') setActiveAgents((prev) => prev.filter((a) => a !== data.agent));
        if (data.type === 'build') setCurrentBuild(data.build);
      };
    } catch (e) {
      // WebSocket server not available yet – that's fine
    }
    return () => { if (ws) ws.close(); };
  }, []);

  return { logs, activeAgents, currentBuild };
}
