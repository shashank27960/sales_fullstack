import React from 'react';
import { Card } from './ui/card';
import { BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const COLORS = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b', '#ef4444', '#06b6d4', '#ec4899', '#6366f1'];

const DataVisualization = ({ data }) => {
  if (!data) return null;

  const renderChart = (chartData, title, type = 'bar') => {
    if (!chartData || chartData.length === 0) return null;

    return (
      <Card className="p-4 mt-4 bg-white border-slate-200">
        <h4 className="text-sm font-semibold mb-3 text-slate-700">{title}</h4>
        <ResponsiveContainer width="100%" height={250}>
          {type === 'pie' ? (
            <PieChart>
              <Pie
                data={chartData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {chartData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          ) : (
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="name" stroke="#64748b" style={{ fontSize: '12px' }} />
              <YAxis stroke="#64748b" style={{ fontSize: '12px' }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#ffffff',
                  border: '1px solid #e2e8f0',
                  borderRadius: '8px',
                  boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
                }}
              />
              <Legend wrapperStyle={{ fontSize: '12px' }} />
              <Bar dataKey="value" fill="#3b82f6" radius={[8, 8, 0, 0]} />
            </BarChart>
          )}
        </ResponsiveContainer>
      </Card>
    );
  };

  return (
    <div className="mt-4 space-y-4">
      {/* Category Statistics */}
      {data.category_stats && data.category_stats.length > 0 && (
        renderChart(
          data.category_stats.map(cat => ({
            name: cat._id || 'Unknown',
            value: cat.count,
            avgPrice: cat.avg_price
          })),
          'Product Categories',
          'bar'
        )
      )}

      {/* Order Status */}
      {data.order_stats && data.order_stats.length > 0 && (
        renderChart(
          data.order_stats.map(status => ({
            name: status._id || 'Unknown',
            value: status.count
          })),
          'Order Status Distribution',
          'pie'
        )
      )}

      {/* Rating Distribution */}
      {data.rating_stats && data.rating_stats.length > 0 && (
        renderChart(
          data.rating_stats.map(rating => ({
            name: `${rating._id} Stars`,
            value: rating.count
          })).reverse(),
          'Customer Ratings',
          'bar'
        )
      )}

      {/* Top Cities */}
      {data.top_cities && data.top_cities.length > 0 && (
        renderChart(
          data.top_cities.map(city => ({
            name: city._id || 'Unknown',
            value: city.count
          })),
          'Top Customer Cities',
          'bar'
        )
      )}

      {/* Overview */}
      {data.overview && (
        <Card className="p-4 mt-4 bg-gradient-to-br from-blue-50 to-indigo-50 border-blue-200">
          <h4 className="text-sm font-semibold mb-3 text-slate-700">Data Overview</h4>
          <div className="grid grid-cols-2 gap-3">
            <div className="bg-white rounded-lg p-3 shadow-sm">
              <p className="text-xs text-slate-600">Products</p>
              <p className="text-xl font-bold text-blue-600">{data.overview.total_products}</p>
            </div>
            <div className="bg-white rounded-lg p-3 shadow-sm">
              <p className="text-xs text-slate-600">Orders</p>
              <p className="text-xl font-bold text-emerald-600">{data.overview.total_orders}</p>
            </div>
            <div className="bg-white rounded-lg p-3 shadow-sm">
              <p className="text-xs text-slate-600">Customers</p>
              <p className="text-xl font-bold text-purple-600">{data.overview.total_customers}</p>
            </div>
            <div className="bg-white rounded-lg p-3 shadow-sm">
              <p className="text-xs text-slate-600">Reviews</p>
              <p className="text-xl font-bold text-amber-600">{data.overview.total_reviews}</p>
            </div>
          </div>
        </Card>
      )}
    </div>
  );
};

export default DataVisualization;
