import React, { useState, useEffect } from 'react';
import api from '../api';
import Navbar from './Navbar';

const History = () => {
    const [history, setHistory] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        const fetchHistory = async () => {
            try {
                const response = await api.get('history/');
                setHistory(response.data);
                setLoading(false);
            } catch (err) {
                setError('Failed to fetch history.');
                setLoading(false);
            }
        };

        fetchHistory();
    }, []);

    return (
        <div className="min-h-screen bg-gray-100">
            <Navbar />
            <div className="container mx-auto p-6">
                <h1 className="text-3xl font-bold mb-6">Upload History</h1>

                {loading && <p>Loading...</p>}
                {error && <p className="text-red-500">{error}</p>}

                <div className="bg-white rounded shadow-md overflow-hidden">
                    <table className="min-w-full">
                        <thead className="bg-gray-200">
                            <tr>
                                <th className="py-3 px-6 text-left">Filename</th>
                                <th className="py-3 px-6 text-left">Upload Date</th>
                                <th className="py-3 px-6 text-left">User</th>
                            </tr>
                        </thead>
                        <tbody>
                            {history.map((item) => (
                                <tr key={item.id} className="border-b hover:bg-gray-50">
                                    <td className="py-3 px-6">{item.filename}</td>
                                    <td className="py-3 px-6">{new Date(item.upload_date).toLocaleString()}</td>
                                    <td className="py-3 px-6">{item.user}</td>
                                </tr>
                            ))}
                            {history.length === 0 && !loading && (
                                <tr>
                                    <td colSpan="3" className="py-4 text-center text-gray-500">No history found.</td>
                                </tr>
                            )}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
};

export default History;
