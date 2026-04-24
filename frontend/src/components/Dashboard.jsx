import { useState, useEffect } from 'react';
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
}