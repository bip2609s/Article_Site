import logo from '/main_logo.svg';
import Button from '../Button/Button';
import Notification from '../Notification/Notification';
import { useState, useEffect } from 'react';
import './Header.css';
import ReCAPTCHA from "react-google-recaptcha";

function Header() {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isAuthOpen, setAuthOpen] = useState(false);
  const [authType, setAuthType] = useState('login');
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    password: '',
    password1: ''
  });
  const [isAuthorised, setAuthorisation] = useState(false);
  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [notification, setNotification] = useState(null);
  const [recaptchaToken, setRecaptchaToken] = useState(null);
  const [currentUser, setCurrentUser] = useState(null);

  const showNotification = (message, type = 'success') => {
    setNotification({ message, type });
  };

  const handleToken = async (e) => {
    setError(null);
    setIsLoading(true);
    try {
      const endpoint = 'http://localhost:8081/api/me';

      const response = await fetch(endpoint, {
        method: 'GET',
        credentials: "include",
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.message || 'Ошибка сервера');
      }
      const result = await response.json();
      if (result['message'] === true) {
        setAuthorisation(true);
      }
      else {
        try {
          const endpoint = 'http://localhost:8081/api/refresh';

          const response = await fetch(endpoint, {
            method: 'POST',
            credentials: "include",
            headers: {
              'Content-Type': 'application/json',
            },
          });

          if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.message || 'Ошибка сервера');
          }
          const result = await response.json();
          console.log('Наличие токена:', result);
          if (result['message'] === true) {
            setAuthorisation(true);
          }

        } catch (error) {
          setError(error.message);
          console.error('Ошибка:', error);
        } finally {
          setIsLoading(false);
        }
      }

    } catch (error) {
      setError(error.message);
      console.error('Ошибка:', error);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    handleToken();
  }, []);

  useEffect(() => {
    const fetchUser = async () => {
      try {
        const response = await fetch('http://localhost:8081/api/me', {
          credentials: 'include'
        });
        
        if (response.ok) {
          const data = await response.json();
          setCurrentUser(data);
        }
      } catch (error) {
        console.error('Ошибка получения пользователя:', error);
      }
    };

    fetchUser();
  }, []);

  const handleAuthClick = () => {
    setIsModalOpen(true);
    setAuthType('login');
  };

  const handleProfile = () => {
    setAuthOpen(true);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);
  
    if (authType === 'signup' && !recaptchaToken) {
      setError('Пожалуйста, пройдите проверку reCAPTCHA');
      setIsLoading(false);
      return;
    }
  
    try {
      if (authType === 'signup') {
        // Проверка reCAPTCHA через прокси
        const recaptchaResponse = await fetch('http://localhost:8081/api/verify-recaptcha', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ token: recaptchaToken }),
        });
      
        if (!recaptchaResponse.ok) {
          throw new Error('Ошибка reCAPTCHA');
        }
  
        const recaptchaResult = await recaptchaResponse.json();
        if (!recaptchaResult.success) {
          throw new Error('reCAPTCHA не пройдена');
        }
      }
  
      // Регистрация
      const endpoint = authType === 'signup'
        ? 'http://localhost:8081/api/signup'
        : 'http://localhost:8081/api/login';
  
      const response = await fetch(endpoint, {
        method: 'POST',
        credentials: 'include',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ...(authType === 'signup' && {
            username: formData.name,
            password1: formData.password1
          }),
          email: formData.email,
          password: formData.password
        })
      });
  
      const result = await response.json();
      if (!response.ok) {
        throw new Error(result.message || 'Ошибка сервера');
      }
  
      if (result.success) {
        setAuthorisation(true);
        handleCloseModal();
        showNotification(result.message);
      }
  
    } catch (error) {
      setError(error.message);
      showNotification(error.message, 'error');
    } finally {
      setIsLoading(false);
      setRecaptchaToken(null);
    }
  };

  const unAuthorise = async () => {
    try {
      const response = await fetch('http://localhost:8081/api/exit', {
        method: 'GET',
        credentials: "include",
        headers: {
          'Content-Type': 'application/json',
        },
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.message || 'Ошибка сервера');
      }

      setAuthOpen(false);
      setAuthorisation(false);
      showNotification(result.message || 'Вы успешно вышли');

    } catch (error) {
      setError(error.message);
      showNotification(error.message, 'error');
    } finally {
      setIsLoading(false);
    }
  };

  const handleCloseModal = () => {
    setIsModalOpen(false);
    setFormData({ name: '', email: '', password: '', password1: '' });
  };

  const handleCloseAuth = () => {
    setAuthOpen(false);
  };

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  return (
    <header>
      <img src={logo} alt="logo" />
      <h1>DIAMOND STORAGE</h1>
      <Button text={isAuthorised === false ? "Вход" : "Профиль"} onClick={isAuthorised === false ? handleAuthClick : handleProfile} />

      {isModalOpen && (
        <div className="modal-overlay">
          <div className="modal">
            <button className="close-btn" onClick={handleCloseModal}>×</button>

            <div className="auth-switch">
              <button
                className={authType === 'login' ? 'active' : ''}
                onClick={() => setAuthType('login')}
              >
                Вход
              </button>
              <button
                className={authType === 'signup' ? 'active' : ''}
                onClick={() => setAuthType('signup')}
              >
                Регистрация
              </button>
            </div>

            <form onSubmit={handleSubmit}>
              {authType === 'signup' && (
                <input
                  type="text"
                  name="name"
                  placeholder="Имя"
                  value={formData.name}
                  onChange={handleInputChange}
                  required
                />
              )}

              <input
                type="email"
                name="email"
                placeholder="Email"
                value={formData.email}
                onChange={handleInputChange}
                required
              />

              <input
                type="password"
                name="password"
                placeholder="Пароль"
                value={formData.password}
                onChange={handleInputChange}
                required
              />

              {authType === 'signup' && (
                <input
                  type="password"
                  name="password1"
                  placeholder="Подтвердите пароль"
                  value={formData.password1}
                  onChange={handleInputChange}
                  required
                />
              )}

              {authType === 'signup' && (
                <>
                  <ReCAPTCHA
                    sitekey="6LdAnTgrAAAAAHiwyHS92s_FvIz8b-3kFaezpKss"
                    onChange={setRecaptchaToken}
                    onExpired={() => setRecaptchaToken(null)}
                  />
                  {error && <p className="error">{error}</p>}
                </>
              )}

              <button type="submit">
                {authType === 'signup' ? 'Зарегистрироваться' : 'Войти'}
              </button>
            </form>
          </div>
        </div>
      )}

      {isAuthOpen && (
        <div className="modal-overlay">
          <div className="modal">
            <button className="close-btn" onClick={handleCloseAuth}>×</button>

            <h2>
              Ваш профиль:
            </h2>

            <section>
              <ul>
                Имя: {currentUser.username}
              </ul>
              <ul>
                Почта: {currentUser.email}
              </ul>
              <ul>
                Написано статей: {currentUser.article_count}
              </ul>
            </section>

            <div className="auth-switch">
              <button
                className='active'
                onClick={unAuthorise}
              >
                Выйти
              </button>
            </div>
          </div>
        </div>
      )}
      {notification && (
        <Notification
          message={notification.message}
          type={notification.type}
          onClose={() => setNotification(null)}
        />
      )}
    </header>
  );
}

export default Header;
