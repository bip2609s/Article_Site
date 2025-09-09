import { useState } from "react";
import { useNavigate } from "react-router-dom";
import Button from "./Button/Button";
import BaseBlockOne from "./BaseBlockOne";
// import './Search_field.css';

export default function SearchField() {
  const [query, setQuery] = useState("");
  const navigate = useNavigate();

  const handleFind = () => {
    if (query.trim()) { // Проверка на пустую строку
      navigate(`/search?query=${encodeURIComponent(query.trim())}`);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === "Enter") handleFind();
  };

  return (
    <BaseBlockOne
      title={
        <input 
          type="text"
          placeholder="Введите название статьи"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={handleKeyPress}
        />
      }
      description={<Button text="Найти" onClick={handleFind} />}
    />
  );
}