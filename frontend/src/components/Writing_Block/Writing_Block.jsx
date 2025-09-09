import Button from '../Button/Button';
import BaseBlockOne from "../BaseBlockOne";
import Notification from '../Notification/Notification';
import { useState, useRef } from 'react';
import './Writing_Block.css';

function Writing_Block() {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    text: '',
  });
  const [isAuthorised, setAuthorisation] = useState(false);
  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [notification, setNotification] = useState(null);
  const [username, setUsername] = useState('anonimous');
  const [selectedImages, setSelectedImages] = useState([]);
  const fileInputRef = useRef(null);


  const handleAuthClick = () => {
    setIsModalOpen(true);
  };

  const showNotification = (message, type = 'success') => {
    setNotification({ message, type });
  };

  const handleCustomFileClick = (e) => {
    e.preventDefault();
    fileInputRef.current.click();
  };

  const handleImageChange = (e) => {
    if (e.target.files) {
      const filesArray = Array.from(e.target.files);
      setSelectedImages(prev => [...prev, ...filesArray]);
    }
  };

  const removeImage = (index) => {
    setSelectedImages(prev => prev.filter((_, i) => i !== index));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);

    if (!formData.name || !formData.text) {
      showNotification("Заполните все поля", 'error');
      setIsLoading(false);
      return;
    }

    const formDataToSend = new FormData();
    formDataToSend.append('author', username);
    formDataToSend.append('title', formData.name);
    formDataToSend.append('content', formData.text);

    selectedImages.forEach(image => {
      formDataToSend.append('images', image);
    });

    try {
      const response = await fetch('http://localhost:8081/api/articles/addarticle', {
        method: 'POST',
        credentials: "include",
        body: formDataToSend
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Ошибка сервера');
      }

      const result = await response.json();
      if (result.success) {
        handleCloseModal();
        showNotification("Вы успешно написали статью");
      }
    } catch (error) {
      setError(error.message);
      showNotification(error.message, 'error');
    } finally {
      setIsLoading(false);
    }
  };

  const handleToken_to_write_article = async (e) => {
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
        setUsername(result['username']);
        handleAuthClick();
      } else {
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
            setUsername(result['username']['username']);
            handleAuthClick();
          } else {
            showNotification("Для написания статьи авторизуйтесь", "error");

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

  const handleCloseModal = () => {
    setIsModalOpen(false);
    setFormData({ name: '', text: ''});
    setSelectedImages([]);
  };

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  return (
    <BaseBlockOne 
      title={'Напишите свою статью'} 
      description={
        <span>
          <Button text="Написать статью" onClick={handleToken_to_write_article} />

          {isModalOpen && (
            <div className="modal-overlay">
              <div className="modal">
                <button className="close-btn" onClick={handleCloseModal}>×</button>

                <form onSubmit={handleSubmit}>
                  <input
                    type="text"
                    name="name"
                    placeholder="Озаглавьте вашу статью"
                    value={formData.name}
                    onChange={handleInputChange}
                    required
                    className="title-input"
                  />

                  <textarea
                    name="text"
                    placeholder="Содержание статьи"
                    value={formData.text}
                    onChange={handleInputChange}
                    required
                    className="content-textarea"
                  />

                  <input
                    type="file"
                    accept="image/*"
                    multiple
                    onChange={handleImageChange}
                    ref={fileInputRef}
                    style={{ display: 'none' }}
                  />

                  <button 
                    className="custom-file-button"
                    onClick={handleCustomFileClick}
                  >
                    Выбрать файлы
                  </button>

                  {selectedImages.length > 0 && (
                    <div className="file-count">
                      Выбрано файлов: {selectedImages.length}
                    </div>
                  )}

                  <div className="image-previews">
                    {selectedImages.map((image, index) => (
                      <div key={index} className="image-preview">
                        <img 
                          src={URL.createObjectURL(image)} 
                          alt={`preview-${index}`}
                          className="preview-image"
                        />
                        <button 
                          type="button" 
                          onClick={() => removeImage(index)}
                          className="remove-image-btn"
                        >
                          ×
                        </button>
                      </div>
                    ))}
                  </div>

                  <button 
                    type="submit" 
                    className="submit-button"
                    disabled={isLoading}
                  >
                    {isLoading ? 'Отправка...' : 'Отправить статью'}
                  </button>
                </form>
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
        </span>
      }
    />
  );
}

export default Writing_Block;
