import { useState, useEffect } from "react";
import api from "../services/api"; // your axios instance (with baseURL=http://127.0.0.1:8000/api)
import "../styles/ProfilePage.css";

export default function ProfilePage() {
  const [profile, setProfile] = useState({
    username: "",
    email: "",
    first_name: "",
    last_name: "",
    bio: "",
    location: "",
    website: "",
    profile_picture: null,
  });
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState("");

  // ✅ Fetch profile on mount
  useEffect(() => {
    api
      .get("/profile/") // ✅ fixed endpoint
      .then((res) => {
        setProfile(res.data);
        setLoading(false);
      })
      .catch((err) => {
        console.error("Error loading profile", err);
        setLoading(false);
      });
  }, []);

  // ✅ Handle input change
  const handleChange = (e) => {
    const { name, value, files } = e.target;
    if (files && files.length > 0) {
      setProfile({ ...profile, [name]: files[0] });
      setPreview(URL.createObjectURL(files[0]));
    } else {
      setProfile({ ...profile, [name]: value });
    }
  };

  // ✅ Save updates
  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage("Saving...");

    const formData = new FormData();
    for (const key in profile) {
      if (profile[key] !== null && profile[key] !== undefined) {
        formData.append(key, profile[key]);
      }
    }

    try {
      const res = await api.put("/profile/", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setProfile((prev) => ({ ...prev, ...res.data }));
      setMessage("✅ Profile updated successfully!");
    } catch (error) {
      console.error("Update failed:", error);
      setMessage("❌ Error updating profile");
    }
  };

  if (loading) return <div className="profile-loading">Loading profile...</div>;

  return (
    <div className="profile-container">
      <h2 className="profile-title">Your Profile</h2>

      <form className="profile-form" onSubmit={handleSubmit}>
        <div className="profile-picture-section">
          <img
            src={
              preview ||
              profile.profile_picture ||
              "https://via.placeholder.com/100?text=No+Image"
            }
            alt="Profile"
            className="profile-picture"
          />
          <input
            type="file"
            name="profile_picture"
            accept="image/*"
            onChange={handleChange}
          />
        </div>

        <div className="profile-field">
          <label>Username</label>
          <input type="text" value={profile.username} disabled />
        </div>

        <div className="profile-field">
          <label>Email</label>
          <input type="email" value={profile.email} disabled />
        </div>

        <div className="profile-field">
          <label>First Name</label>
          <input
            name="first_name"
            value={profile.first_name || ""}
            onChange={handleChange}
            placeholder="Your first name"
          />
        </div>

        <div className="profile-field">
          <label>Last Name</label>
          <input
            name="last_name"
            value={profile.last_name || ""}
            onChange={handleChange}
            placeholder="Your last name"
          />
        </div>

        <div className="profile-field">
          <label>Bio</label>
          <textarea
            name="bio"
            value={profile.bio || ""}
            onChange={handleChange}
            placeholder="Tell us something about yourself"
          />
        </div>

        <div className="profile-field">
          <label>Location</label>
          <input
            name="location"
            value={profile.location || ""}
            onChange={handleChange}
            placeholder="Your location"
          />
        </div>

        <div className="profile-field">
          <label>Website</label>
          <input
            name="website"
            value={profile.website || ""}
            onChange={handleChange}
            placeholder="https://example.com"
          />
        </div>

        <button className="profile-save-btn" type="submit">
          Save Changes
        </button>

        {message && <p className="profile-message">{message}</p>}
      </form>
    </div>
  );
}
