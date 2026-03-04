import { Suspense, lazy } from "react";
import { Link, Route, Routes } from "react-router-dom";

const LandingPage = lazy(() => import("./pages/LandingPage"));
const UploadPage = lazy(() => import("./pages/UploadPage"));
const DashboardPage = lazy(() => import("./pages/DashboardPage"));

export default function App() {
  return (
    <div className="layout">
      <header className="container nav">
        <div className="brand">MedIntel AI</div>
        <nav className="nav-links">
          <Link to="/">Home</Link>
          <Link to="/upload">Upload</Link>
          <Link to="/dashboard">Dashboard</Link>
        </nav>
      </header>

      <Suspense
        fallback={
          <div className="container">
            <div className="card panel" style={{ marginTop: 20 }}>
              Loading workspace...
            </div>
          </div>
        }
      >
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/upload" element={<UploadPage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
        </Routes>
      </Suspense>

      <footer className="container footer">
        MedIntel AI | Clinical Decision Intelligence Engine
      </footer>
    </div>
  );
}
