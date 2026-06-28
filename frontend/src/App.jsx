import { useState, useEffect } from 'react';
import { Bot, Cpu, GitBranch, Wrench, Activity, Send } from 'lucide-react';
import { GlassPanel } from './components/GlassPanel';
import { useAgentSocket } from './hooks/useAgentSocket';

export default function App() {
  const { logs, activeAgents, currentBuild } = useAgentSocket();
  const [health, setHealth] = useState({ cpu: 0, ram: 0, disk: 0 });

  // Fetch real system health every 5 seconds
  useEffect(() => {
    const fetchHealth = () => {
      fetch('http://localhost:8000/api/system-health/')
        .then(res => res.json())
        .then(data => setHealth({
          cpu: data.cpu_percent,
          ram: data.memory_percent,
          disk: data.disk_percent,
        }))
        .catch(() => {});
    };
    fetchHealth();
    const interval = setInterval(fetchHealth, 5000);
    return () => clearInterval(interval);
  }, []);

  // Handle agent task submission
  const handleSubmit = (e) => {
    const input = document.getElementById('taskInput');
    const task = input.value.trim();
    if (!task) return;
    fetch('http://localhost:8000/api/run-agent/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ task }),
    })
      .then(res => res.json())
      .then(data => {
        console.log('Agent started:', data);
        input.value = '';
      })
      .catch(err => console.error('Failed to start agent:', err));
  };

  return (
    <div className="min-h-screen p-4 md:p-8">
      <header className="flex justify-between items-center mb-8">
        <h1 className="text-3xl md:text-4xl font-bold">AI Command Center</h1>
        <div className="flex items-center gap-2 px-4 py-2 rounded-full bg-green-500/20 text-green-400 border border-green-500/30">
          <span className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
          Online
        </div>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 md:gap-6 mb-8">
        <GlassPanel>
          <div className="flex items-center gap-2 mb-3 text-blue-400">
            <Bot className="w-5 h-5" />
            <h2 className="font-semibold">Active Agents</h2>
          </div>
          <p className="text-3xl font-bold">{activeAgents.length}</p>
          <div className="mt-2 flex flex-wrap gap-1">
            {activeAgents.map((agent) => (
              <span key={agent} className="px-2 py-1 text-xs rounded-full bg-blue-500/20 text-blue-300">
                {agent}
              </span>
            ))}
          </div>
        </GlassPanel>

        <GlassPanel>
          <div className="flex items-center gap-2 mb-3 text-purple-400">
            <Cpu className="w-5 h-5" />
            <h2 className="font-semibold">System Health</h2>
          </div>
          <div className="grid grid-cols-3 gap-2">
            <div><span className="text-xs text-gray-400">CPU</span><p className="text-lg font-mono">{health.cpu}%</p></div>
            <div><span className="text-xs text-gray-400">RAM</span><p className="text-lg font-mono">{health.ram}%</p></div>
            <div><span className="text-xs text-gray-400">Disk</span><p className="text-lg font-mono">{health.disk}%</p></div>
          </div>
        </GlassPanel>

        <GlassPanel>
          <div className="flex items-center gap-2 mb-3 text-green-400">
            <GitBranch className="w-5 h-5" />
            <h2 className="font-semibold">Current Build</h2>
          </div>
          <p className="text-lg">{currentBuild || "No active build"}</p>
        </GlassPanel>

        <GlassPanel>
          <div className="flex items-center gap-2 mb-3 text-yellow-400">
            <Wrench className="w-5 h-5" />
            <h2 className="font-semibold">Quick Actions</h2>
          </div>
          <div className="flex flex-wrap gap-2">
            <button className="px-3 py-1.5 text-sm rounded-lg bg-white/10 hover:bg-white/20 transition">Run Agent</button>
            <button className="px-3 py-1.5 text-sm rounded-lg bg-white/10 hover:bg-white/20 transition">Index</button>
            <button className="px-3 py-1.5 text-sm rounded-lg bg-white/10 hover:bg-white/20 transition">Deploy</button>
          </div>
        </GlassPanel>
      </div>

      <GlassPanel>
        <div className="flex items-center gap-2 mb-4">
          <Activity className="w-5 h-5" />
          <h2 className="font-semibold">Live Logs</h2>
        </div>
        <div className="h-64 overflow-y-auto font-mono text-sm space-y-1 bg-black/20 rounded-lg p-3">
          {logs.length === 0 && <p className="text-gray-500">Waiting for agent activity...</p>}
          {logs.map((log, i) => (
            <p key={i} className="text-gray-300 border-b border-white/5 pb-1">{log}</p>
          ))}
        </div>
      </GlassPanel>

      {/* Interactive prompt */}
      <GlassPanel className="mt-8">
        <h2 className="font-semibold mb-4 flex items-center gap-2">
          <span>💬</span> Ask the AI
        </h2>
        <div className="flex gap-2">
          <input
            type="text"
            placeholder="e.g., Build me a Django REST API for Tasks..."
            className="flex-1 bg-black/30 border border-white/10 rounded-lg px-4 py-2 text-white placeholder-gray-500 focus:outline-none focus:border-blue-400/50"
            id="taskInput"
            onKeyDown={(e) => e.key === 'Enter' && handleSubmit(e)}
          />
          <button
            onClick={handleSubmit}
            className="px-4 py-2 bg-blue-500/20 hover:bg-blue-500/30 text-blue-300 rounded-lg transition flex items-center gap-2"
          >
            <Send className="w-4 h-4" /> Run Agent
          </button>
        </div>
      </GlassPanel>
    </div>
  );
}
