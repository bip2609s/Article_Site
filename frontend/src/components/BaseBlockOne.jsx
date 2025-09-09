import './BaseBlockOne.css';

function BaseBlockOne({title, description}){
  return(
    <div className="glowing-box">
      <div className="glowing-box-content">
        <strong>{title}</strong>
        <p>{description}</p>
      </div>
    </div>
  )
}

export default BaseBlockOne
