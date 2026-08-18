import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [loading, setLoading] = useState(false);
  const [responseMessage, setResponseMessage] = useState('');

  const runScenario1 = async () => {
    setLoading(true);
    setResponseMessage('');
    try {
      const res = await axios.post('http://localhost:8000/api/run-otm-login', {
        username: 'SKAP.ADMIN',
        password: 'your_password',
        otm_url: 'http://your-otm-server-url/GC3/glog.webserver.servlet.umc1.login'
      });
      setResponseMessage(res.data.message);
    } catch (err) {
      setResponseMessage(err.response?.data?.detail || 'Automation failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container" style={{ padding: '20px', fontFamily: 'Arial' }}>
      <h2>Automation Demo Scenarios</h2>
      <p>Click a button below to run the corresponding scenario:</p>
      
      <table border="1" cellPadding="10" style={{ width: '100%', borderCollapse: 'collapse', marginTop: '20px' }}>
        <thead>
          <tr style={{ backgroundColor: '#f2f2f2' }}>
            <th>Automation Scenario Description</th>
            <th>Run Scenario</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Login OTM & Open Order Management Dashboard</td>
            <td>
              <button 
                onClick={runScenario1} 
                disabled={loading}
                style={{ backgroundColor: '#007bff', color: 'white', padding: '6px 12px', border: 'none', cursor: 'pointer' }}
              >
                {loading ? 'Running...' : 'Run Scenario 1'}
              </button>
            </td>
          </tr>
        </tbody>
      </table>

      {responseMessage && (
        <div style={{ marginTop: '20px', padding: '10px', background: '#e9ecef' }}>
          <strong>Status:</strong> {responseMessage}
        </div>
      )}
    </div>
  );
}

export default App;