import React from "react";
import { Link } from "react-router-dom";
const AdminDashboard = () => (<div className="container"><h1>🔧 Admin Dashboard</h1><Link to="/admin/moderation" className="card" style={{display:"block",marginTop:"1rem",textDecoration:"none"}}><h3>📋 Moderation Queue</h3><p>Review pending letters</p></Link></div>);
export default AdminDashboard;
