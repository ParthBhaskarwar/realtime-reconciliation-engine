import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './routes/Dashboard';
import UploadLogs from './routes/UploadLogs';
import Mismatches from './routes/Mismatches';

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/upload" element={<UploadLogs />} />
          <Route path="/mismatches" element={<Mismatches />} />
          <Route path="/mismatches/:runId" element={<Mismatches />} />
        </Routes>
      </Layout>
    </Router>
  );
}

export default App;

