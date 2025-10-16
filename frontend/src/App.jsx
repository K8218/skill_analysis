import { useState, useEffect } from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import './App.css';

function App() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      setLoading(true);
      const response = await fetch('http://127.0.0.1:8000/stats/overview');
      if (!response.ok) throw new Error('Failed to fetch data');
      const data = await response.json();
      setStats(data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // Transform CPD data for Recharts
  const cpdData = stats?.cpd_levels
    ? Object.entries(stats.cpd_levels).map(([level, count]) => ({
        level: level,
        count: count,
      }))
    : [];

  // Transform Skills data (top 5 only - matching the reference image)
  const skillsData = stats?.skills
    ? Object.entries(stats.skills)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 5)
        .map(([skill, count]) => ({
          skill: skill,
          count: count,
        }))
    : [];

  // Transform Experience data
  const experienceData = stats?.experience_bands
    ? Object.entries(stats.experience_bands)
        .map(([band, count]) => ({
          years: band === 'Unknown' ? 'Unknown' : band,
          count: count,
        }))
    : [];

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
        <p>Loading SkillAnalytics Dashboard...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="error-container">
        <div className="error">
          <h2>⚠️ Error Loading Data</h2>
          <p>{error}</p>
          <p className="error-hint">Make sure the backend is running on http://127.0.0.1:8000</p>
          <button onClick={fetchStats}>Retry</button>
        </div>
      </div>
    );
  }

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <div className="header-content">
          <div className="company-logo">VERSION1</div>
          <h1 className="title">SkillAnalytics</h1>
        </div>
      </header>

      {/* Dashboard Container */}
      <div className="dashboard-container">
        {/* CPD Levels Chart */}
        <div className="chart-section">
          <h2 className="chart-title">CPD LEVELS</h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={cpdData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#2d4a4a" />
              <XAxis dataKey="level" stroke="#fff" />
              <YAxis stroke="#fff" />
              <Tooltip
                contentStyle={{ backgroundColor: '#1e3a3a', border: 'none' }}
                labelStyle={{ color: '#fff' }}
              />
              <Bar dataKey="count" fill="#4dd8d8" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Skills Chart */}
        <div className="chart-section">
          <h2 className="chart-title">SKILLS</h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={skillsData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#2d4a4a" />
              <XAxis dataKey="skill" stroke="#fff" angle={-15} textAnchor="end" height={80} />
              <YAxis stroke="#fff" />
              <Tooltip
                contentStyle={{ backgroundColor: '#1e3a3a', border: 'none' }}
                labelStyle={{ color: '#fff' }}
              />
              <Bar dataKey="count" fill="#4dd8d8" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Experience Chart */}
        <div className="chart-section">
          <h2 className="chart-title">EXPERIENCE</h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={experienceData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#2d4a4a" />
              <XAxis dataKey="years" stroke="#fff" />
              <YAxis stroke="#fff" />
              <Tooltip
                contentStyle={{ backgroundColor: '#1e3a3a', border: 'none' }}
                labelStyle={{ color: '#fff' }}
              />
              <Bar dataKey="count" fill="#4dd8d8" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Footer */}
      <footer className="footer">
        © 2025 Version1. All rights reserved.
      </footer>
    </div>
  );
}

export default App;
