import { BrowserRouter, Routes, Route } from "react-router-dom";
import { AuthProvider } from "./auth";
import Navbar from "./components/Navbar";
import ProtectedRoute from "./components/ProtectedRoute";
import Marketplace from "./pages/Marketplace";
import ServiceDetail from "./pages/ServiceDetail";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Checkout from "./pages/Checkout";
import UserDashboard from "./pages/UserDashboard";
import VendorDashboard from "./pages/VendorDashboard";
import AdminDashboard from "./pages/AdminDashboard";

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Navbar />
        <Routes>
          <Route path="/" element={<Marketplace />} />
          <Route path="/services/:id" element={<ServiceDetail />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />

          {/* End-user only */}
          <Route path="/checkout/:serviceId" element={
            <ProtectedRoute roles={["user"]}><Checkout /></ProtectedRoute>} />
          <Route path="/dashboard" element={
            <ProtectedRoute roles={["user"]}><UserDashboard /></ProtectedRoute>} />

          {/* Vendor only */}
          <Route path="/vendor" element={
            <ProtectedRoute roles={["vendor"]}><VendorDashboard /></ProtectedRoute>} />

          {/* Admin only */}
          <Route path="/admin" element={
            <ProtectedRoute roles={["admin"]}><AdminDashboard /></ProtectedRoute>} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
