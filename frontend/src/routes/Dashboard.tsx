import { useEffect, useState } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { getSummaryStats, runReconciliation } from '../api/client';
import { StatsSummary, SystemName } from '../api/types';
import SummaryCards from '../components/SummaryCards';
import HeatmapChart from '../components/HeatmapChart';

export default function Dashboard() {
  const [stats, setStats] = useState<StatsSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [reconciling, setReconciling] = useState(false);

  const fetchStats = async () => {
    try {
      setLoading(true);
      const data = await getSummaryStats();
      setStats(data);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch stats');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStats();
  }, []);

  const handleReconcile = async () => {
    try {
      setReconciling(true);
      await runReconciliation({
        system_a: SystemName.CORE,
        system_b: SystemName.GATEWAY,
        timestamp_tolerance_seconds: 2,
      });
      // Refresh stats after reconciliation
      await fetchStats();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to run reconciliation');
    } finally {
      setReconciling(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
        <p className="text-red-800">Error: {error}</p>
      </div>
    );
  }

  if (!stats) {
    return null;
  }

  // Prepare line chart data
  const lineChartData = stats.mismatches_over_time.reduce((acc, item) => {
    const existing = acc.find((d) => d.time === item.time_bucket);
    if (existing) {
      existing.count += item.count;
    } else {
      acc.push({ time: item.time_bucket, count: item.count });
    }
    return acc;
  }, [] as { time: string; count: number }[]);

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <button
          onClick={handleReconcile}
          disabled={reconciling}
          className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {reconciling ? 'Reconciling...' : 'Run Reconciliation'}
        </button>
      </div>

      <SummaryCards stats={stats} />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold mb-4">Mismatches Over Time</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={lineChartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="time" angle={-45} textAnchor="end" height={80} tick={{ fontSize: 10 }} />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="count" stroke="#ef4444" strokeWidth={2} name="Mismatches" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold mb-4">Mismatches by Type</h3>
          <div className="space-y-3">
            {Object.entries(stats.mismatches_by_type).map(([type, count]) => (
              <div key={type} className="flex justify-between items-center">
                <span className="text-sm text-gray-600">{type.replace(/_/g, ' ')}</span>
                <span className="text-lg font-semibold text-gray-900">{count}</span>
              </div>
            ))}
            {Object.keys(stats.mismatches_by_type).length === 0 && (
              <p className="text-gray-500 text-center py-4">No mismatches recorded</p>
            )}
          </div>
        </div>
      </div>

      <HeatmapChart data={stats.mismatches_over_time} />
    </div>
  );
}

