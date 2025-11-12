import { useState } from "react";
import api from "../services/api";
import { useNavigate } from "react-router-dom";
import "../styles/CreatePost.css";

export default function CreatePost() {
  const [form, setForm] = useState({ title: "", content: "" });
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const handleChange = (e) =>
    setForm({ ...form, [e.target.name]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await api.post("posts/create/", form);
      navigate("/");
    } catch (err) {
      setError(err.response?.data?.error || "Failed to create post");
    }
  };

  return (
    
    <div className="create-post-container">
      <h2>Create a Post</h2>
      {error && <p className="error">{error}</p>}
      <form onSubmit={handleSubmit}>
        <input
          name="title"
          placeholder="Title"
          onChange={handleChange}
          required
        />
        <textarea
          name="content"
          placeholder="Content"
          onChange={handleChange}
          required
        />
        <button type="submit">Publish</button>
      </form>
    </div>
  );
}
