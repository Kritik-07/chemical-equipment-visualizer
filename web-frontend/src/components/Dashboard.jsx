import React, { useState, useEffect } from 'react';
import { Bar } from 'react-chartjs-2';
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend } from 'chart.js';
import api from '../api';
import Navbar from './Navbar';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

const Dashboard = () => {
    const [file, setFile] = useState(null);
    const [summary, setSummary] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleFileChange = (e) => {
        setFile(e.target.files[0]);
    };

    const handleUpload = async (e) => {
        e.preventDefault();
        if (!file) return;

        const formData = new FormData();
        formData.append('file', file);

        setLoading(true);
        setError('');

        try {
            const response = await api.post('upload/', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            });
            fetchSummary(response.data.id);
        } catch (err) {
            setError('Upload failed. Please check the file format.');
            setLoading(false);
        }
    };

    const fetchSummary = async (datasetId) => {
        try {
            const response = await api.get(`summary/${datasetId}/`);
            setSummary(response.data);
            setLoading(false);
        } catch (err) {
            setError('Failed to fetch summary.');
            setLoading(false);
        }
    };

    const downloadReport = async () => {
        if (!summary) return;
        try {
            const response = await api.get(`report/${summary.dataset_id}/`, {
                responseType: 'blob',
            });
            const url = window.URL.createObjectURL(new Blob([response.data]));
            const link = document.createElement('a');
            link.href = url;
            link.setAttribute('download', `report_${summary.dataset_id}.pdf`);
            document.body.appendChild(link);
            link.click();
        } catch (err) {
            setError('Failed to download report.');
        }
    };

    const chartData = summary ? {
        labels: summary.type_distribution.map(item => item.equipment_type),
        datasets: [
            {
                label: 'Equipment Count',
                data: summary.type_distribution.map(item => item.count),
                backgroundColor: 'rgba(53, 162, 235, 0.5)',
            },
        ],
    } : null;

    return (
        <div className="min-h-screen bg-gray-100">
            <Navbar />
            <div className="container mx-auto p-6">
                <h1 className="text-3xl font-bold mb-6">Dashboard</h1>

                <div className="bg-white p-6 rounded shadow-md mb-6">
                    <h2 className="text-xl font-semibold mb-4">Upload CSV</h2>
                    <form onSubmit={handleUpload} className="flex items-center gap-4">
                        <input type="file" accept=".csv" onChange={handleFileChange} className="border p-2 rounded" />
                        <button type="submit" disabled={loading} className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600 disabled:bg-gray-400">
                            {loading ? 'Uploading...' : 'Upload'}
                        </button>
                    </form>
                    {error && <p className="text-red-500 mt-2">{error}</p>}
                </div>

                {summary && (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div className="bg-white p-6 rounded shadow-md">
                            <h2 className="text-xl font-semibold mb-4">Statistics</h2>
                            <p><strong>Total Equipment:</strong> {summary.total_count}</p>
                            <p><strong>Avg Flowrate:</strong> {summary.averages.flowrate?.toFixed(2)}</p>
                            <p><strong>Avg Pressure:</strong> {summary.averages.pressure?.toFixed(2)}</p>
                            <p><strong>Avg Temperature:</strong> {summary.averages.temperature?.toFixed(2)}</p>
                            <button onClick={downloadReport} className="mt-4 bg-green-500 text-white px-4 py-2 rounded hover:bg-green-600">
                                Download PDF Report
                            </button>
                        </div>
                        <div className="bg-white p-6 rounded shadow-md">
                            <h2 className="text-xl font-semibold mb-4">Type Distribution</h2>
                            <Bar data={chartData} />
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
};

export default Dashboard;
