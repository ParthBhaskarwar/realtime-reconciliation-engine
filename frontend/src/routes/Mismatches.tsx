import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { getMismatches, getReconciliationRuns } from '../api/client';
import { Mismatch, ReconciliationRun, MismatchType } from '../api/types';
import MismatchTable from '../components/MismatchTable';

export default function Mismatches() {
  const { runId } = useParams<{ runId?: string }>();
  const [runs, setRuns] = useState<ReconciliationRun[]>([]);
  const [selectedRunId, setSelectedRunId] = useState<number | null>(
    runId ? parseInt(runId) : null
  );
  const [mismatches, setMismatches] = useState<Mismatch[]>([]);
  const [loading, setLoading] = useState(false);
  const [filterType, setFilterType] = useState<MismatchType | ''>('');
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    const fetchRuns = async () => {
      try {
        const data = await getReconciliationRuns();
        setRuns(data);
        if (data.length > 0 && !selectedRunId) {
          setSelectedRunId(data[0].id);
        }
      } catch (error) {
        console.error('Failed to fetch runs:', error);
      }
    };
    fetchRuns();
  }, []);

  useEffect(() => {
    if (selectedRunId) {
      const fetchMismatches = async () => {
        try {
          setLoading(true);
          const data = await getMismatches(selectedRunId, {
            type: filterType || undefined,
            page: 1,
            page_size: 1000,
          });
          setMismatches(data);
        } catch (error) {
          console.error('Failed to fetch mismatches:', error);
        } finally {
          setLoading(false);
        }
      };
      fetchMismatches();
    }
  }, [selectedRunId, filterType]);

  const filteredMismatches = mismatches.filter((m) => {
    if (searchTerm) {
      return m.txn_external_id.toLowerCase().includes(searchTerm.toLowerCase());
    }
    return true;
  });

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Mismatches</h1>

      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Reconciliation Run
            </label>
            <select
              value={selectedRunId || ''}
              onChange={(e) => setSelectedRunId(parseInt(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="">Select a run...</option>
              {runs.map((run) => (
                <option key={run.id} value={run.id}>
                  Run #{run.id} - {run.system_a} vs {run.system_b} ({new Date(run.started_at).toLocaleString()})
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Filter by Type
            </label>
            <select
              value={filterType}
              onChange={(e) => setFilterType(e.target.value as MismatchType | '')}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="">All Types</option>
              {Object.values(MismatchType).map((type) => (
                <option key={type} value={type}>
                  {type.replace(/_/g, ' ')}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Search by Transaction ID
            </label>
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Enter transaction ID..."
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            />
          </div>
        </div>
      </div>

      {selectedRunId && (
        <div className="mb-4 text-sm text-gray-600">
          Showing {filteredMismatches.length} of {mismatches.length} mismatches
        </div>
      )}

      <MismatchTable mismatches={filteredMismatches} isLoading={loading} />
    </div>
  );
}

