// src/pages/LoginPage.jsx
import { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { FaUniversity, FaUserTag } from 'react-icons/fa';
import api from '../services/api';
import '../styles/login.css';

const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID;

const LoginPage = ({ onLogin }) => {
  const navigate = useNavigate();
  const googleButtonRef = useRef(null);
  const [role, setRole] = useState('aluno');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const profiles = [
    { id: 'convidado', label: 'Convidado', icon: '👤', description: 'Acesso limitado apenas para visualização' },
    { id: 'aluno', label: 'Aluno', icon: '🎓', description: 'Pode reservar salas para estudo' },
    { id: 'docente', label: 'Docente', icon: '👨‍🏫', description: 'Prioridade nas reservas' },
    { id: 'secretariado', label: 'Secretariado', icon: '📋', description: 'Aprova reservas e gere conflitos' },
    { id: 'administrador', label: 'Administrador', icon: '⚙️', description: 'Acesso total ao sistema' }
  ];

  const getDefaultPage = (userRole) => {
    switch (userRole) {
      case 'administrador':
        return '/gerir-salas';
      case 'secretariado':
        return '/pendentes';
      case 'docente':
      case 'aluno':
      case 'convidado':
      default:
        return '/salas';
    }
  };

  const completeLogin = (userData) => {
    const userRole = userData?.role_name || userData?.role_details?.name || role;

    if (onLogin) {
      onLogin(userData);
    }

    navigate(getDefaultPage(userRole));
  };

  useEffect(() => {
    if (!GOOGLE_CLIENT_ID) {
      setError('Configure VITE_GOOGLE_CLIENT_ID no frontend para ativar o login Google.');
      return;
    }

    const renderGoogleButton = () => {
      if (!window.google?.accounts?.id || !googleButtonRef.current) return;

      googleButtonRef.current.innerHTML = '';
      window.google.accounts.id.initialize({
        client_id: GOOGLE_CLIENT_ID,
        callback: async ({ credential }) => {
          setError('');
          setIsLoading(true);

          const result = await api.googleLogin(credential, role);
          setIsLoading(false);

          if (result.success && result.user) {
            completeLogin(result.user);
          } else {
            setError(result.error || 'Erro ao autenticar com Google.');
          }
        }
      });

      window.google.accounts.id.renderButton(googleButtonRef.current, {
        theme: 'outline',
        size: 'large',
        text: 'signin_with',
        shape: 'rectangular',
        width: 320,
        locale: 'pt-PT'
      });
    };

    if (window.google?.accounts?.id) {
      renderGoogleButton();
      return;
    }

    const existingScript = document.querySelector('script[src="https://accounts.google.com/gsi/client"]');
    if (existingScript) {
      existingScript.addEventListener('load', renderGoogleButton);
      return () => existingScript.removeEventListener('load', renderGoogleButton);
    }

    const script = document.createElement('script');
    script.src = 'https://accounts.google.com/gsi/client';
    script.async = true;
    script.defer = true;
    script.onload = renderGoogleButton;
    script.onerror = () => setError('Não foi possível carregar o login Google.');
    document.body.appendChild(script);

    return () => {
      script.onload = null;
      script.onerror = null;
    };
  }, [role]);

  const handleSubmit = (event) => {
    event.preventDefault();

    if (!GOOGLE_CLIENT_ID) {
      setError('Configure VITE_GOOGLE_CLIENT_ID no frontend para ativar o login Google.');
    }
  };

  return (
    <div className="login-container">
      <div className="login-background">
        <div className="login-overlay"></div>

        <div className="login-box">
          <div className="login-header">
            <div className="university-icon">
              <FaUniversity />
            </div>
            <h1>Sistema de Reservas</h1>
            <p>Universidade de Évora</p>
          </div>

          <form onSubmit={handleSubmit} className="login-form">
            {error && (
              <div className="error-message">
                <span>⚠️</span>
                <p>{error}</p>
              </div>
            )}

            <div className="form-group">
              <label>
                <FaUserTag className="input-icon" />
                Perfil de Acesso
              </label>
              <select
                value={role}
                onChange={(event) => setRole(event.target.value)}
                className="login-select"
              >
                {profiles.map((profile) => (
                  <option key={profile.id} value={profile.id}>
                    {profile.icon} {profile.label} - {profile.description}
                  </option>
                ))}
              </select>
              <small className="input-hint">
                Selecione primeiro o perfil com que deseja aceder ao sistema
              </small>
            </div>

            <div className="form-group google-login-group">
              <label>Autenticação Google</label>
              <div className="google-button-wrapper">
                {isLoading ? (
                  <div className="google-loading">
                    <div className="spinner-small"></div>
                    A autenticar...
                  </div>
                ) : (
                  <div ref={googleButtonRef}></div>
                )}
              </div>
              <small className="input-hint">
                Entre com uma conta @uevora.pt ou @alunos.uevora.pt
              </small>
            </div>

            <div className="login-info">
              <p className="info-title">Informação de acesso</p>
              <p>O sistema só aceita emails institucionais da Universidade de Évora.</p>
              <p>Perfis administrativos precisam de estar previamente atribuídos no backend.</p>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;
