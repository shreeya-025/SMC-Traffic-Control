import React, { useState, useEffect } from 'react';

function App() {
  const [alerts, setAlerts] = useState([]);
  const [signal, setSignal] = useState({});
  const [densityData, setDensityData] = useState({});

  useEffect(() => {
    // Connect to WebSocket for stats and alerts
    const wsStats = new WebSocket('ws://localhost:8000/ws/stats');
    
    wsStats.onmessage = (event) => {
      const data = JSON.parse(event.data);
      
      setSignal(data.signal || {});
      setDensityData(data.data || {});
      
      // Extract alerts from all cameras
      let allAlerts = [];
      Object.keys(data.data || {}).forEach(camId => {
        if (data.data[camId].alerts) {
          allAlerts = [...allAlerts, ...data.data[camId].alerts];
        }
      });
      
      setAlerts(allAlerts.slice(-8).reverse());
    };

    return () => wsStats.close();
  }, []);

  return (
    <div className="min-h-screen bg-[#0f1115] text-white p-6 font-sans">
      <header className="mb-8 flex justify-between items-center glass p-6">
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-400 to-emerald-400 bg-clip-text text-transparent">SMC Traffic Control</h1>
          <p className="text-gray-400 mt-1">Density-Based AI Management System</p>
        </div>
        <div className="flex gap-4">
          <div className="glass px-6 py-2 flex flex-col items-center border-l-4 border-l-emerald-500">
            <span className="text-xs text-gray-500 uppercase tracking-widest font-bold">Signal Logic</span>
            <span className="text-white font-mono text-xl">DENSITY-PRIORITY</span>
          </div>
          <div className="glass px-4 py-2 flex flex-col items-center">
            <span className="text-xs text-gray-400 uppercase">System Status</span>
            <span className="text-emerald-400 font-semibold flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></div>
              Live
            </span>
          </div>
        </div>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Main CCTV Feed Area */}
        <div className="lg:col-span-3 space-y-6">
          <div className="glass p-6">
            <h2 className="text-xl font-semibold mb-6 flex items-center gap-2 text-gray-200 uppercase tracking-wider">
               <span className="w-2 h-6 bg-blue-500 rounded-full"></span>
               Live Junction Monitoring
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* JUNCTION 1 */}
              <div className="group aspect-video bg-black rounded-2xl overflow-hidden border border-white/10 relative shadow-2xl hover:border-blue-500/50 transition-all duration-500">
                <div className="absolute top-4 left-4 bg-black/80 px-3 py-1.5 rounded-lg text-xs font-bold text-white backdrop-blur-md z-20 border border-white/10">
                  JUNCTION 1 - MAIN
                </div>
                <div className="absolute top-4 right-4 flex gap-2 z-20">
                   {signal.active_green === 'JUNCTION_1' ? (
                     <div className="bg-emerald-500/90 text-white text-xs px-4 py-2 rounded-full animate-pulse font-black shadow-[0_0_20px_rgba(16,185,129,0.5)] border border-white/20">
                       GREEN ({signal.time_remaining}s)
                     </div>
                   ) : (
                    <div className="bg-red-500/20 text-red-500 text-xs px-4 py-2 rounded-full font-bold border border-red-500/30">
                       RED
                    </div>
                   )}
                </div>
                <VideoFeed camId="JUNCTION_1" />
                <div className="absolute bottom-4 left-4 right-4 h-1 bg-white/10 rounded-full overflow-hidden z-20">
                    <div 
                        className="h-full bg-blue-500 transition-all duration-1000" 
                        style={{ width: `${densityData['JUNCTION_1']?.density || 0}%` }}
                    ></div>
                </div>
              </div>
              
              {/* JUNCTION 2 */}
              <div className="group aspect-video bg-black rounded-2xl overflow-hidden border border-white/10 relative shadow-2xl hover:border-blue-500/50 transition-all duration-500">
                <div className="absolute top-4 left-4 bg-black/80 px-3 py-1.5 rounded-lg text-xs font-bold text-white backdrop-blur-md z-20 border border-white/10">
                  JUNCTION 2 - CROSS
                </div>
                <div className="absolute top-4 right-4 flex gap-2 z-20">
                   {signal.active_green === 'JUNCTION_2' ? (
                     <div className="bg-emerald-500/90 text-white text-xs px-4 py-2 rounded-full animate-pulse font-black shadow-[0_0_20px_rgba(16,185,129,0.5)] border border-white/20">
                       GREEN ({signal.time_remaining}s)
                     </div>
                   ) : (
                    <div className="bg-red-500/20 text-red-500 text-xs px-4 py-2 rounded-full font-bold border border-red-500/30">
                       RED
                    </div>
                   )}
                </div>
                <VideoFeed camId="JUNCTION_2" />
                <div className="absolute bottom-4 left-4 right-4 h-1 bg-white/10 rounded-full overflow-hidden z-20">
                    <div 
                        className="h-full bg-blue-500 transition-all duration-1000" 
                        style={{ width: `${densityData['JUNCTION_2']?.density || 0}%` }}
                    ></div>
                </div>
              </div>
            </div>
          </div>

          {/* Traffic Logic Status */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="glass p-6 text-center group hover:bg-white/10 transition-all">
                <div className="text-4xl font-black text-blue-400 mb-2 group-hover:scale-110 transition-transform">{densityData['JUNCTION_1']?.density || 0}%</div>
                <div className="text-sm text-gray-400 font-bold uppercase tracking-widest">Junction 1 Density</div>
              </div>
              <div className="glass p-6 text-center group hover:bg-white/10 transition-all">
                <div className="text-4xl font-black text-orange-400 mb-2 group-hover:scale-110 transition-transform">{densityData['JUNCTION_2']?.density || 0}%</div>
                <div className="text-sm text-gray-400 font-bold uppercase tracking-widest">Junction 2 Density</div>
              </div>
              <div className="glass p-6 flex flex-col justify-center items-center relative overflow-hidden">
                <div className="absolute top-0 right-0 p-2">
                    <div className="w-12 h-12 rounded-full bg-emerald-500/10 flex items-center justify-center">
                        <div className="w-4 h-4 rounded-full bg-emerald-500 animate-ping"></div>
                    </div>
                </div>
                <div className="text-xl font-black text-emerald-400 mb-1">{signal.active_green?.replace('_', ' ') || 'STANDBY'}</div>
                <div className="text-sm text-gray-400 font-bold uppercase tracking-widest">Active Corridor</div>
              </div>
          </div>
        </div>

        {/* Sidebar Alerts */}
        <div className="glass p-6 h-full flex flex-col">
          <div className="flex items-center justify-between mb-8">
            <h2 className="text-xl font-bold text-gray-200 tracking-tight">CONTROL LOGS</h2>
            <span className="bg-red-500 text-white text-[10px] px-2 py-1 rounded-sm font-black uppercase">
              {alerts.length} New
            </span>
          </div>

          <div className="space-y-4 flex-1 overflow-y-auto no-scrollbar pr-1">
            {alerts.map((alert, idx) => (
              <div key={idx} className={`rounded-xl p-4 border transition-all duration-300 transform hover:-translate-y-1
                ${alert.type === 'emergency' ? 'bg-red-500/10 border-red-500/30' : 
                  alert.type === 'parking' ? 'bg-orange-500/10 border-orange-500/30' : 
                  'bg-white/5 border-white/10'}
              `}>
                <div className="flex justify-between items-start mb-3">
                  <span className={`text-[10px] px-2 py-1 rounded font-black tracking-tighter uppercase
                    ${alert.type === 'emergency' ? 'bg-red-600 text-white' : 
                      alert.type === 'parking' ? 'bg-orange-500 text-white' : 
                      'bg-blue-500 text-white'}
                  `}>
                    {alert.type}
                  </span>
                  <span className="text-[10px] text-gray-500 font-mono tracking-widest">{alert.time}</span>
                </div>
                <p className={`text-sm font-medium leading-relaxed ${alert.type === 'emergency' ? 'text-red-200' : 'text-gray-300'}`}>
                    {alert.message}
                </p>
              </div>
            ))}
            {alerts.length === 0 && (
              <div className="text-center text-gray-500 py-20 italic text-sm">
                No critical incidents detected.
              </div>
            )}
          </div>
          
          <div className="mt-8 pt-6 border-t border-white/5">
             <div className="text-[10px] text-gray-600 font-bold uppercase mb-2">Network Backbone</div>
             <div className="bg-black/40 rounded-lg p-3 flex items-center justify-between">
                <span className="text-xs text-emerald-500 font-bold">STABLE</span>
                <span className="text-[10px] text-gray-500 font-mono">245ms</span>
             </div>
          </div>
        </div>
      </div>
      
      <style dangerouslySetInnerHTML={{ __html: `
        .no-scrollbar::-webkit-scrollbar { display: none; }
        .no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
      ` }} />
    </div>
  );
}

// Component to handle WebSocket binary video feeds
function VideoFeed({ camId }) {
  const [imageSrc, setImageSrc] = useState(null);

  useEffect(() => {
    const ws = new WebSocket(`ws://localhost:8000/ws/video/${camId}`);
    ws.binaryType = 'blob';

    ws.onmessage = (event) => {
      // Create object URL from blob
      const url = URL.createObjectURL(event.data);
      setImageSrc(url);
      
      // Cleanup previous URL to avoid memory leak
      return () => URL.revokeObjectURL(url);
    };

    return () => ws.close();
  }, [camId]);

  if (!imageSrc) return (
    <div className="w-full h-full flex flex-col items-center justify-center bg-[#0a0a0a]">
        <div className="w-10 h-10 border-4 border-blue-500/20 border-t-blue-500 rounded-full animate-spin mb-4"></div>
        <div className="text-xs font-bold text-gray-600 tracking-widest uppercase">Initializing {camId} Feed</div>
    </div>
  );

  return <img src={imageSrc} alt={`${camId} Feed`} className="w-full h-full object-cover" />;
}

export default App;
