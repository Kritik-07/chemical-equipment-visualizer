import React from 'react';
import { Link, useNavigate } from 'react-router-dom';

const Navbar = () => {
    const navigate = useNavigate();

    const handleLogout = () => {
        localStorage.removeItem('token');
        navigate('/login');
    };

    return (
        <nav className="bg-gray-800 text-white p-4">
            <div className="container mx-auto flex justify-between items-center">
                <Link to="/dashboard" className="text-xl font-bold">Chemical Visualizer</Link>
                <div className="flex gap-4">
                    <Link to="/dashboard" className="hover:text-gray-300">Dashboard</Link>
                    <Link to="/history" className="hover:text-gray-300">History</Link>
                    <button onClick={handleLogout} className="hover:text-red-300">Logout</button>
                </div>
            </div>
        </nav>
    );
};

export default Navbar;
