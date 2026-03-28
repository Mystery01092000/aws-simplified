import { Routes, Route } from 'react-router-dom';
import { Login } from './pages/Login';
import { Canvas } from './pages/Canvas';
import { Roles } from './pages/Roles';
import { AdminDashboard } from './pages/AdminDashboard';

function App() {
  return (
    <div className="app-container" style={{ height: '100vh', width: '100vw', display: 'flex' }}>
      <Routes>
        <Route path="/" element={<Login />} />
        <Route path="/canvas" element={<Canvas />} />
        <Route path="/roles" element={<Roles />} />
        <Route path="/admin" element={<AdminDashboard />} />
      </Routes>
    </div>
  );
}

export default App;
