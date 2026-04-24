import { useState, useEffect, useRef } from 'react';
import { useParams, Link } from 'react-router-dom';
import api from '../api';
import { ArrowLeft, Play, RefreshCw, CheckCircle2, XCircle, Clock, Terminal } from 'lucide-react';

export default function ProjectDetails() {
  const { id } = useParams();
  const [project, setProject] = useState(null);
  const [executions, setExecutions] = useState([]);
  const [triggering, setTriggering] = useState(false);
  const logsEndRef = useRef(null);

  const fetchDetails = async () => {
    try {
      // Need to fetch individual project details or all and find (optimizing for simulation)
      const projRes = await api.get('/projects');
      setProject(projRes.data.find(p => p.id === parseInt(id)));
      
      const execRes = await api.get(`/pipelines/${id}`);
      setExecutions(execRes.data);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchDetails();
    const interval = setInterval(fetchDetails, 2000); // Poll for live updates
    return () => clearInterval(interval);
  }, [id]);

  useEffect(() => {
    if (logsEndRef.current) {
      logsEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [executions]);

  const triggerPipeline = async () => {
    setTriggering(true);
    try {
      await api.post(`/pipelines/trigger/${id}`);
      fetchDetails();
    } catch (err) {
      console.error(err);
    } finally {
      setTriggering(false);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'SUCCESS': return 'text-emerald-400 border-emerald-400/30 bg-emerald-400/10';
      case 'FAILED': return 'text-rose-400 border-rose-400/30 bg-rose-400/10';
      case 'PENDING': return 'text-slate-400 border-slate-400/30 bg-slate-400/10';
      default: return 'text-blue-400 border-blue-400/30 bg-blue-400/10';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'SUCCESS': return <CheckCircle2 className="w-5 h-5 text-emerald-400" />;
      case 'FAILED': return <XCircle className="w-5 h-5 text-rose-400" />;
      case 'PENDING': return <Clock className="w-5 h-5 text-slate-400" />;
      default: return <RefreshCw className="w-5 h-5 text-blue-400 animate-spin" />;
    }
  };

  if (!project) return <div className="p-8 text-center text-slate-400">Loading project details...</div>;

  const latestExecution = executions[0];

  return (
    <div className="min-h-screen p-8 max-w-7xl mx-auto">
      <Link to="/" className="inline-flex items-center gap-2 text-slate-400 hover:text-cyan-400 transition-colors mb-8 font-medium">
        <ArrowLeft className="w-4 h-4" /> Back to Dashboard
      </Link>
      
      <div className="bg-slate-800/40 border border-slate-700 p-8 rounded-2xl mb-8 flex justify-between items-center relative overflow-hidden">
        <div className="absolute top-0 left-0 w-1 h-full bg-cyan-500"></div>
        <div>
          <h1 className="text-3xl font-bold text-slate-100 mb-2">{project.name}</h1>
          <p className="text-slate-400">{project.description}</p>
          <div className="mt-4 text-sm text-slate-500 font-mono bg-slate-900/50 inline-block px-3 py-1.5 rounded">
            {project.repositoryUrl}
          </div>
        </div>
        <button
          onClick={triggerPipeline}
          disabled={triggering || (latestExecution && !['SUCCESS', 'FAILED'].includes(latestExecution.status))}
          className="disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2 bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-400 hover:to-teal-400 text-white px-6 py-3 rounded-xl font-bold transition-all shadow-lg shadow-emerald-500/20 transform active:scale-95"
        >
          <Play className="w-5 h-5" fill="currentColor" /> Trigger Pipeline
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-6">
          <div className="bg-slate-900 rounded-2xl border border-slate-700 overflow-hidden shadow-2xl">
            <div className="bg-slate-800/80 px-4 py-3 border-b border-slate-700 flex items-center gap-2">
              <Terminal className="w-4 h-4 text-slate-400" />
              <span className="text-sm font-medium text-slate-300">Live Execution Logs</span>
              <div className="ml-auto flex gap-2">
                <div className="w-3 h-3 rounded-full border border-slate-600"></div>
                <div className="w-3 h-3 rounded-full border border-slate-600"></div>
                <div className="w-3 h-3 rounded-full border border-slate-600"></div>
              </div>
            </div>
            <div className="p-4 h-[500px] overflow-y-auto font-mono text-sm leading-relaxed text-slate-300 bg-[#0A0F1C]">
              {latestExecution ? (
                <>
                  {latestExecution.logs?.split('\n').map((line, i) => (
                    <div key={i} className="mb-1">
                      {line && <span className="text-slate-500 mr-4">[{new Date(latestExecution.startTime).toLocaleTimeString()}]</span>}
                      <span className={line.includes('FAILED') ? 'text-red-400' : line.includes('SUCCESS') ? 'text-emerald-400' : 'text-slate-300'}>
                        {line}
                      </span>
                    </div>
                  ))}
                  <div ref={logsEndRef} />
                </>
              ) : (
                <div className="text-slate-600 italic mt-4 text-center">No pipeline executions yet. Trigger one to see logs.</div>
              )}
            </div>
          </div>
        </div>

        <div>
          <h3 className="text-xl font-bold text-slate-100 mb-6">Execution History</h3>
          <div className="space-y-4">
            {executions.map(exec => (
              <div key={exec.id} className="bg-slate-800/40 border border-slate-700 rounded-xl p-5 hover:border-slate-600 transition-colors">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-slate-300 font-medium font-mono text-sm">#EXEC-{exec.id}</span>
                  <div className={`flex items-center gap-2 text-xs font-bold px-2.5 py-1 rounded-full border ${getStatusColor(exec.status)}`}>
                    {getStatusIcon(exec.status)}
                    {exec.status}
                  </div>
                </div>
                <div className="text-xs text-slate-500 flex justify-between">
                  <span>Started: {new Date(exec.startTime).toLocaleString()}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}