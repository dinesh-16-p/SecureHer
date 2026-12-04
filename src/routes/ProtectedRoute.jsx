import React, { useState } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import { Shield, LogOut, LayoutDashboard } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import Button from '../components/common/Button';
import Card from '../components/common/Card';

export const ProtectedRoute = ({ children }) => {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <p style={{ color: 'var(--color-primary)', fontWeight: 600 }}>Loading SecureHer...</p>
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return children;
};

export const PublicOnlyRoute = ({ children }) => {
  const { user, userProfile, loading, logout } = useAuth();
  const [signingOut, setSigningOut] = useState(false);
  const navigate = useNavigate();

  if (loading) {
    return null;
  }

  if (user) {
    const handleSwitchAccount = async () => {
      setSigningOut(true);
      try {
        await logout();
      } finally {
        setSigningOut(false);
      }
    };

    return (
      <div
        style={{
          minHeight: '100vh',
          backgroundColor: 'var(--color-background)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          padding: '2rem 1.5rem'
        }}
      >
        <div style={{ width: '100%', maxWidth: '460px' }}>
          <Card padding="lg" style={{ textAlign: 'center' }}>
            <div
              style={{
                width: '3.5rem',
                height: '3.5rem',
                borderRadius: '50%',
                backgroundColor: 'var(--color-primary)',
                color: '#FFFFFF',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                margin: '0 auto 1rem auto'
              }}
            >
              <Shield size={28} />
            </div>
            <h2 style={{ fontSize: '1.5rem', fontWeight: 800, color: 'var(--color-primary)', marginBottom: '0.5rem' }}>
              Already Signed In
            </h2>
            <p style={{ color: 'var(--color-text-muted)', fontSize: '0.95rem', marginBottom: '1.5rem', lineHeight: 1.5 }}>
              You are currently signed in as{' '}
              <strong>{userProfile?.fullName || user.displayName || 'SecureHer User'}</strong>
              {user.email ? ` (${user.email})` : ''}. Continue to your dashboard or sign out to log in / create a different account.
            </p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
              <Button variant="primary" fullWidth size="lg" icon={LayoutDashboard} onClick={() => navigate('/dashboard')}>
                Continue to Dashboard
              </Button>
              <Button variant="outline" fullWidth size="md" icon={LogOut} loading={signingOut} onClick={handleSwitchAccount}>
                Sign Out & Switch Account
              </Button>
            </div>
          </Card>
        </div>
      </div>
    );
  }

  return children;
};
