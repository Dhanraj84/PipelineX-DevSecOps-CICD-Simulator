import os

base_dir = "C:/Users/ASUS/OneDrive/Desktop/PipelineX – DevSecOps CICD Simulator/frontend/src"

files = {
    "App.jsx": """import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Login from './components/Login';
import Dashboard from './components/Dashboard';
import ProjectDetails from './components/ProjectDetails';
import { useState, useEffect } from 'react';

function App() {
  const [token, setToken] = useState(localStorage.getItem('token'));

  useEffect(() => {
    const handleStorageChange = () => {
      setToken(localStorage.getItem('token'));
    };
    window.addEventListener('storage', handleStorageChange);
    return () => window.removeEventListener('storage', handleStorageChange);
  }, []);

  return (
    <Router>
      <div className="min-h-screen bg-slate-900 text-slate-200 font-sans selection:bg-blue-500/30">
        <Routes>
          <Route path="/login" element={!token ? <Login setToken={setToken} /> : <Navigate to="/" />} />
          <Route path="/" element={token ? <Dashboard setToken={setToken} /> : <Navigate to="/login" />} />
          <Route path="/projects/:id" element={token ? <ProjectDetails /> : <Navigate to="/login" />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;""",

    "api.js": """import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8080/api',
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default api;""",

    "components/Login.jsx": """import { useState } from 'react';
import api from '../api';
import { Activity } from 'lucide-react';

export default function Login({ setToken }) {
  const [isLogin, setIsLogin] = useState(true);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      const endpoint = isLogin ? '/auth/login' : '/auth/signup';
      const res = await api.post(endpoint, { username, password });
      
      if (isLogin) {
        localStorage.setItem('token', res.data.token);
        localStorage.setItem('username', res.data.username);
        setToken(res.data.token);
        window.dispatchEvent(new Event('storage'));
      } else {
        alert('Signup successful! Please login.');
        setIsLogin(true);
      }
    } catch (err) {
      setError(err.response?.data || 'An error occurred');
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center p-4">
      <div className="w-full max-w-md bg-slate-800/50 backdrop-blur-xl p-8 rounded-2xl border border-slate-700/50 shadow-2xl relative overflow-hidden">
        <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-blue-500 to-cyan-400"></div>
        <div className="flex items-center justify-center mb-8 gap-3">
          <Activity className="w-10 h-10 text-cyan-400" />
          <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-400 to-cyan-300 bg-clip-text text-transparent">PipelineX</h1>
        </div>
        
        <h2 className="text-xl text-slate-300 font-medium mb-6 text-center">
          {isLogin ? 'Sign in to your account' : 'Create a new account'}
        </h2>

        {error && <div className="bg-red-500/10 border border-red-500/50 text-red-400 p-3 rounded-lg mb-6 text-sm">{typeof error === 'string' ? error : 'Authentication failed'}</div>}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm text-slate-400 mb-1">Username</label>
            <input
              type="text"
              className="w-full bg-slate-900/50 border border-slate-700 rounded-lg px-4 py-2.5 text-slate-200 focus:outline-none focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 transition-colors"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </div>
          <div>
            <label className="block text-sm text-slate-400 mb-1">Password</label>
            <input
              type="password"
              className="w-full bg-slate-900/50 border border-slate-700 rounded-lg px-4 py-2.5 text-slate-200 focus:outline-none focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 transition-colors"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>
          <button
            type="submit"
            className="w-full bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-500 hover:to-cyan-500 text-white font-medium py-2.5 rounded-lg transition-all transform active:scale-[0.98] shadow-lg shadow-blue-500/25"
          >
            {isLogin ? 'Sign In' : 'Sign Up'}
          </button>
        </form>

        <div className="mt-6 text-center text-sm text-slate-400">
          {isLogin ? "Don't have an account? " : "Already have an account? "}
          <button
            onClick={() => setIsLogin(!isLogin)}
            className="text-cyan-400 hover:text-cyan-300 font-medium transition-colors"
          >
            {isLogin ? 'Sign up' : 'Sign in'}
          </button>
        </div>
      </div>
    </div>
  );
}""",

    "components/Dashboard.jsx": """import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../api';
import { Activity, LogOut, Plus, Folder, GitBranch } from 'lucide-react';

export default function Dashboard({ setToken }) {
  const [projects, setProjects] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [newProject, setNewProject] = useState({ name: '', description: '', repositoryUrl: '' });
  const username = localStorage.getItem('username');

  const fetchProjects = async () => {
    try {
      const res = await api.get('/projects');
      setProjects(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchProjects();
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('username');
    setToken(null);
    window.dispatchEvent(new Event('storage'));
  };

  const handleCreateProject = async (e) => {
    e.preventDefault();
    try {
      await api.post('/projects', newProject);
      setShowModal(false);
      setNewProject({ name: '', description: '', repositoryUrl: '' });
      fetchProjects();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="min-h-screen p-8 max-w-7xl mx-auto">
      <header className="flex justify-between items-center mb-12">
        <div className="flex items-center gap-3">
          <Activity className="w-8 h-8 text-cyan-400" />
          <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-cyan-300 bg-clip-text text-transparent">PipelineX</h1>
        </div>
        <div className="flex items-center gap-6">
          <span className="text-slate-400 text-sm">Welcome, <strong className="text-slate-200">{username}</strong></span>
          <button onClick={handleLogout} className="flex items-center gap-2 text-slate-400 hover:text-red-400 transition-colors text-sm font-medium">
            <LogOut className="w-4 h-4" /> Logout
          </button>
        </div>
      </header>

      <div className="flex justify-between items-end mb-8">
        <div>
          <h2 className="text-3xl font-bold text-slate-100 mb-2">Projects</h2>
          <p className="text-slate-400">Manage and monitor your CI/CD pipelines.</p>
        </div>
        <button
          onClick={() => setShowModal(true)}
          className="flex items-center gap-2 bg-cyan-600 hover:bg-cyan-500 text-white px-5 py-2.5 rounded-lg font-medium transition-all shadow-lg shadow-cyan-500/20"
        >
          <Plus className="w-5 h-5" /> New Project
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {projects.map(project => (
          <Link key={project.id} to={`/projects/${project.id}`} className="block group">
            <div className="bg-slate-800/40 border border-slate-700/50 p-6 rounded-xl hover:bg-slate-800/80 hover:border-cyan-500/50 transition-all duration-300 h-full relative overflow-hidden">
              <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-slate-700 to-slate-600 group-hover:from-blue-500 group-hover:to-cyan-400 transition-all duration-500"></div>
              <div className="flex items-start gap-4 mb-4">
                <div className="p-3 bg-slate-900/50 rounded-lg text-cyan-400 group-hover:scale-110 transition-transform">
                  <Folder className="w-6 h-6" />
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-slate-200 group-hover:text-cyan-300 transition-colors">{project.name}</h3>
                  <p className="text-sm text-slate-400 line-clamp-2 mt-1">{project.description}</p>
                </div>
              </div>
              <div className="flex items-center gap-2 text-xs text-slate-500 mt-4 bg-slate-900/50 p-2 rounded-md">
                <GitBranch className="w-3.5 h-3.5" />
                <span className="truncate">{project.repositoryUrl}</span>
              </div>
            </div>
          </Link>
        ))}
        {projects.length === 0 && (
          <div className="col-span-full py-16 text-center bg-slate-800/20 border border-slate-800 rounded-xl border-dashed">
            <Folder className="w-12 h-12 text-slate-600 mx-auto mb-4" />
            <p className="text-slate-400">No projects found. Create one to get started!</p>
          </div>
        )}
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-slate-800 p-8 rounded-2xl border border-slate-700 max-w-md w-full shadow-2xl relative">
            <h3 className="text-xl font-bold mb-6 text-slate-100">Create New Project</h3>
            <form onSubmit={handleCreateProject} className="space-y-4">
              <div>
                <label className="block text-sm text-slate-400 mb-1">Project Name</label>
                <input
                  type="text"
                  required
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-slate-200 focus:outline-none focus:border-cyan-500 transition-colors"
                  value={newProject.name}
                  onChange={e => setNewProject({...newProject, name: e.target.value})}
                />
              </div>
              <div>
                <label className="block text-sm text-slate-400 mb-1">Description</label>
                <textarea
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-slate-200 focus:outline-none focus:border-cyan-500 transition-colors resize-none h-24"
                  value={newProject.description}
                  onChange={e => setNewProject({...newProject, description: e.target.value})}
                />
              </div>
              <div>
                <label className="block text-sm text-slate-400 mb-1">Repository URL</label>
                <input
                  type="text"
                  required
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-slate-200 focus:outline-none focus:border-cyan-500 transition-colors"
                  value={newProject.repositoryUrl}
                  onChange={e => setNewProject({...newProject, repositoryUrl: e.target.value})}
                />
              </div>
              <div className="flex justify-end gap-3 mt-8">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-5 py-2.5 rounded-lg text-slate-400 hover:bg-slate-700/50 transition-colors text-sm font-medium"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="bg-cyan-600 hover:bg-cyan-500 text-white px-6 py-2.5 rounded-lg text-sm font-medium transition-colors"
                >
                  Create
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}""",

    "components/ProjectDetails.jsx": """import { useState, useEffect, useRef } from 'react';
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
                  {latestExecution.logs?.split('\\n').map((line, i) => (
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
}"""
}

for rel_path, content in files.items():
    full_path = os.path.join(base_dir, rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)

print("Frontend components created successfully.")
