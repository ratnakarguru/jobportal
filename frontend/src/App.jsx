import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import 'bootstrap/dist/css/bootstrap.min.css';
import Register from "./pages/register";
import Login from './pages/login';
import Dashboard from './pages/dashboard';
import SelectRole from './pages/select_role';
import ProfileSetup from './pages/profile_setup';
import UploadResume from './pages/upload_resume';
import Profile from './pages/profile_page';
import JobsPage from './pages/job_page';
import TipsPage from './pages/tips';
import Settings from './pages/setting';
import RegisterRecruiter from './pages/rec_register';
import { dashboardPath, getStoredUserId } from './utils/routing';
import RegisterRecruiter from './pages/rec_register';


function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Register />} />
        <Route path="/recruiter_register" element={<RegisterRecruiter />} />
        <Route path="/login" element={<Login />} />
        <Route path="/dashboard" element={<Navigate to={dashboardPath()} replace />} />
        <Route
  path="/dashboard/:userId"
  element={
    localStorage.getItem("role") === "recruiter"
      ? <RecruiterDashboard />
      : <Dashboard />
  }
/>
        <Route path="/select-role/:userId" element={<SelectRole />} />
        <Route path='/profile-setup/:userId' element={<ProfileSetup/>} />
        <Route path='/upload-resume/:userId' element={<UploadResume/>} />
        <Route path='/profile' element={<Navigate to={getStoredUserId() ? `/profile/${getStoredUserId()}` : '/login'} replace />} />
        <Route path='/profile/:userId' element={<Profile/>} />
        <Route path='/settings' element={<Navigate to={getStoredUserId() ? `/settings/${getStoredUserId()}` : '/login'} replace />} />
        <Route path='/settings/:userId' element={<Settings/>} />
        <Route path='/tips' element={<TipsPage/>} />
        <Route path='/jobs' element={<JobsPage/>} />
        <Route path="/companies" element={<Navigate to="/jobs" replace />} />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
export default App;
