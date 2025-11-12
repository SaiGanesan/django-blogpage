import { useEffect, useState } from "react";
import api from "../services/api";
import "../styles/Notifications.css";

export default function Notifications() {
  const [notifs, setNotifs] = useState([]);

  useEffect(() => {
    api.get("notifications/").then((res) => setNotifs(res.data.notifications));
  }, []);

  return (
    <div className="notifications-container">
      <h2>Notifications</h2>

      {notifs.length === 0 ? (
        <p className="no-notifs">No notifications yet ✨</p>
      ) : (
        notifs.map((n, i) => (
          <div key={i} className="notification-card">
            <span className="notification-dot"></span>
            <p className="notification-message">{n.message}</p>
          </div>
        ))
      )}
    </div>
  );
}
