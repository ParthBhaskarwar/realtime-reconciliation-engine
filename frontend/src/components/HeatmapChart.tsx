import { useMemo } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { MismatchTimeSeries } from '../api/types';

interface HeatmapChartProps {
  data: MismatchTimeSeries[];
}

export default function HeatmapChart({ data }: HeatmapChartProps) {
  // Transform data for stacked bar chart
  const chartData = useMemo(() => {
    const grouped = data.reduce((acc, item) => {
      if (!acc[item.time_bucket]) {
        acc[item.time_bucket] = {
          time: item.time_bucket,
          MISSING_IN_A: 0,
          MISSING_IN_B: 0,
          AMOUNT_MISMATCH: 0,
          TIMESTAMP_MISMATCH: 0,
          STATUS_MISMATCH: 0,
        };
      }
      acc[item.time_bucket][item.type] = item.count;
      return acc;
    }, {} as Record<string, any>);

    return Object.values(grouped);
  }, [data]);

  if (chartData.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-lg font-semibold mb-4">Mismatches Over Time</h3>
        <p className="text-gray-500 text-center py-8">No data available</p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h3 className="text-lg font-semibold mb-4">Mismatches Over Time (Heatmap)</h3>
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis
            dataKey="time"
            angle={-45}
            textAnchor="end"
            height={80}
            interval={0}
            tick={{ fontSize: 10 }}
          />
          <YAxis />
          <Tooltip />
          <Legend />
          <Bar dataKey="MISSING_IN_A" stackId="a" fill="#fbbf24" name="Missing in A" />
          <Bar dataKey="MISSING_IN_B" stackId="a" fill="#f59e0b" name="Missing in B" />
          <Bar dataKey="AMOUNT_MISMATCH" stackId="a" fill="#fb923c" name="Amount Mismatch" />
          <Bar dataKey="TIMESTAMP_MISMATCH" stackId="a" fill="#3b82f6" name="Timestamp Mismatch" />
          <Bar dataKey="STATUS_MISMATCH" stackId="a" fill="#ef4444" name="Status Mismatch" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

