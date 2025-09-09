import './Button.css'

function Button({ text, onClick }) {
  return (
    <button className="button active" onClick={onClick}>
      {text}
    </button>
  )
}

export default Button
