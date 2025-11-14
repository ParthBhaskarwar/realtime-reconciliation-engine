import { useState } from 'react';
import { uploadCsv, SystemName } from '../api/client';

export default function UploadLogs() {
  const [coreFile, setCoreFile] = useState<File | null>(null);
  const [gatewayFile, setGatewayFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  const handleCoreUpload = async () => {
    if (!coreFile) {
      setMessage({ type: 'error', text: 'Please select a file for Core Banking' });
      return;
    }

    try {
      setUploading(true);
      setMessage(null);
      const result = await uploadCsv(SystemName.CORE, coreFile);
      setMessage({ type: 'success', text: `Successfully uploaded ${result.count} transactions from Core Banking` });
      setCoreFile(null);
    } catch (error) {
      setMessage({ type: 'error', text: error instanceof Error ? error.message : 'Failed to upload Core Banking file' });
    } finally {
      setUploading(false);
    }
  };

  const handleGatewayUpload = async () => {
    if (!gatewayFile) {
      setMessage({ type: 'error', text: 'Please select a file for Payment Gateway' });
      return;
    }

    try {
      setUploading(true);
      setMessage(null);
      const result = await uploadCsv(SystemName.GATEWAY, gatewayFile);
      setMessage({ type: 'success', text: `Successfully uploaded ${result.count} transactions from Payment Gateway` });
      setGatewayFile(null);
    } catch (error) {
      setMessage({ type: 'error', text: error instanceof Error ? error.message : 'Failed to upload Payment Gateway file' });
    } finally {
      setUploading(false);
    }
  };

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Upload Transaction Logs</h1>

      {message && (
        <div
          className={`mb-6 p-4 rounded-lg ${
            message.type === 'success' ? 'bg-green-50 border border-green-200 text-green-800' : 'bg-red-50 border border-red-200 text-red-800'
          }`}
        >
          {message.text}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-semibold mb-4">Core Banking CSV</h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Select CSV file
              </label>
              <input
                type="file"
                accept=".csv"
                onChange={(e) => setCoreFile(e.target.files?.[0] || null)}
                className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
                disabled={uploading}
              />
            </div>
            <button
              onClick={handleCoreUpload}
              disabled={uploading || !coreFile}
              className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {uploading ? 'Uploading...' : 'Upload Core Banking CSV'}
            </button>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-semibold mb-4">Payment Gateway CSV</h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Select CSV file
              </label>
              <input
                type="file"
                accept=".csv"
                onChange={(e) => setGatewayFile(e.target.files?.[0] || null)}
                className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-green-50 file:text-green-700 hover:file:bg-green-100"
                disabled={uploading}
              />
            </div>
            <button
              onClick={handleGatewayUpload}
              disabled={uploading || !gatewayFile}
              className="w-full px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {uploading ? 'Uploading...' : 'Upload Payment Gateway CSV'}
            </button>
          </div>
        </div>
      </div>

      <div className="mt-8 bg-gray-50 rounded-lg p-6">
        <h3 className="text-lg font-semibold mb-4">CSV Format</h3>
        <p className="text-sm text-gray-600 mb-2">
          CSV files should have the following columns:
        </p>
        <div className="bg-white rounded p-4 font-mono text-sm">
          <code>txn_id,amount,timestamp,status</code>
        </div>
        <p className="text-sm text-gray-600 mt-4 mb-2">Example:</p>
        <div className="bg-white rounded p-4 font-mono text-sm">
          <code>
            TXN001,1000.50,2024-01-15T10:30:00,SUCCESS<br />
            TXN002,500.25,2024-01-15T10:31:00,FAILED<br />
            TXN003,750.00,2024-01-15T10:32:00,PENDING
          </code>
        </div>
        <p className="text-sm text-gray-600 mt-4">
          <strong>Status values:</strong> SUCCESS, FAILED, PENDING<br />
          <strong>Timestamp format:</strong> ISO 8601 (e.g., 2024-01-15T10:30:00 or 2024-01-15 10:30:00)
        </p>
      </div>
    </div>
  );
}

