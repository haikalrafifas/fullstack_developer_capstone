import React, { useState } from "react";
import "./Register.css";
import Header from "../Header/Header";

const Register = () => {
  const [userName, setUserName] = useState("");
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const register = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const res = await fetch("/djangoapp/registration", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          userName,
          firstName,
          lastName,
          email,
          password,
        }),
      });
      const json = await res.json();
      if (res.ok && json.status === "Registered") {
        sessionStorage.setItem("username", json.userName);
        sessionStorage.setItem("firstname", json.firstName || "");
        sessionStorage.setItem("lastname", json.lastName || "");
        window.location.href = "/";
      } else {
        setError(json.error || json.status || "Registration failed.");
      }
    } catch (err) {
      setError("Unable to reach the registration service. Please try again.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div>
      <Header />
      <div className="register_container">
        <h1 className="header">Sign-up</h1>
        <form className="inputs" onSubmit={register}>
          <div className="input">
            <input
              type="text"
              name="username"
              placeholder="Username"
              className="input_field"
              value={userName}
              onChange={(e) => setUserName(e.target.value)}
              aria-label="Username"
              required
            />
          </div>
          <div className="input">
            <input
              type="text"
              name="firstname"
              placeholder="First Name"
              className="input_field"
              value={firstName}
              onChange={(e) => setFirstName(e.target.value)}
              aria-label="First Name"
              required
            />
          </div>
          <div className="input">
            <input
              type="text"
              name="lastname"
              placeholder="Last Name"
              className="input_field"
              value={lastName}
              onChange={(e) => setLastName(e.target.value)}
              aria-label="Last Name"
              required
            />
          </div>
          <div className="input">
            <input
              type="email"
              name="email"
              placeholder="Email"
              className="input_field"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              aria-label="Email"
              required
            />
          </div>
          <div className="input">
            <input
              type="password"
              name="psw"
              placeholder="Password"
              className="input_field"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              aria-label="Password"
              required
            />
          </div>
          {error && <p className="register_error" role="alert">{error}</p>}
          <div className="submit_panel">
            <input
              className="submit"
              type="submit"
              value="Register"
              disabled={submitting}
            />
          </div>
        </form>
        <p className="register_login_link">
          Already have an account? <a href="/login">Login</a>
        </p>
      </div>
    </div>
  );
};

export default Register;
