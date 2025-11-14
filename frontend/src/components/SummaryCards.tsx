import { StatsSummary } from '../api/types';

interface SummaryCardsProps {
  stats: StatsSummary;
}

export default function SummaryCards({ stats }: SummaryCardsProps) {
  const coreStats = stats.total_transactions_per_system.find(s => s.system_name === 'CORE');
  const gatewayStats = stats.total_transactions_per_system.find(s => s.system_name === 'GATEWAY');

  const cards = [
    {
      title: 'Core Banking Transactions',
      value: coreStats?.total_transactions || 0,
      color: 'bg-blue-500',
    },
    {
      title: 'Payment Gateway Transactions',
      value: gatewayStats?.total_transactions || 0,
      color: 'bg-green-500',
    },
    {
      title: 'Total Reconciliations',
      value: stats.total_reconciliations,
      color: 'bg-purple-500',
    },
    {
      title: 'Latest Mismatches',
      value: stats.latest_run?.mismatched_count || 0,
      color: 'bg-red-500',
    },
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      {cards.map((card, index) => (
        <div
          key={index}
          className="bg-white rounded-lg shadow-md p-6 border-l-4"
          style={{ borderLeftColor: card.color.replace('bg-', '').split('-')[1] === 'blue' ? '#3b82f6' : card.color.replace('bg-', '').split('-')[1] === 'green' ? '#10b981' : card.color.replace('bg-', '').split('-')[1] === 'purple' ? '#8b5cf6' : '#ef4444' }}
        >
          <h3 className="text-sm font-medium text-gray-600 mb-2">{card.title}</h3>
          <p className="text-3xl font-bold text-gray-900">{card.value.toLocaleString()}</p>
        </div>
      ))}
    </div>
  );
}

