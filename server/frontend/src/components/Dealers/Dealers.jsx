import React, { useState, useEffect } from "react";
import { useParams } from "react-router-dom";
import "./Dealers.css";
import "../assets/style.css";
import Header from "../Header/Header";
import review_icon from "../assets/reviewicon.png";

const Dealers = () => {
  const [dealersList, setDealersList] = useState([]);
  const [states, setStates] = useState([]);
  const [selectedState, setSelectedState] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const params = useParams();
  const routeState = params.state || "";

  const dealer_url = "/djangoapp/get_dealers";

  const loadDealers = async (state) => {
    setLoading(true);
    setError("");
    try {
      const url = !state || state === "All" ? dealer_url : `${dealer_url}/${state}`;
      const res = await fetch(url, { method: "GET" });
      const retobj = await res.json();
      if (retobj.status === 200) {
        const found = Array.from(retobj.dealers || []);
        setDealersList(found);
        if (!states.length) {
          setStates(Array.from(new Set(found.map((dealer) => dealer.state))).sort());
        }
      } else {
        setError(retobj.error || "Unable to load dealerships.");
      }
    } catch (err) {
      setError("Unable to reach the dealership service.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    setSelectedState(routeState || "All");
    loadDealers(routeState);
    fetch(dealer_url)
      .then((res) => res.json())
      .then((data) => {
        if (data.status === 200) {
          setStates(Array.from(new Set((data.dealers || []).map((d) => d.state))).sort());
        }
      })
      .catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [routeState]);

  const filterDealers = (state) => {
    setSelectedState(state);
    if (state === "All") {
      window.history.replaceState({}, "", "/dealers");
      loadDealers("");
    } else {
      window.history.replaceState({}, "", `/dealers/${encodeURIComponent(state)}`);
      loadDealers(state);
    }
  };

  const isLoggedIn = sessionStorage.getItem("username") != null;

  return (
    <div>
      <Header />
      <div className="dealers_container">
        <h2>
          {selectedState && selectedState !== "All"
            ? `Dealerships in ${selectedState}`
            : "All Dealerships"}
        </h2>
        {error && <p className="alert alert-danger" role="alert">{error}</p>}
        <table className="table table-striped table-hover">
          <thead>
            <tr>
              <th>ID</th>
              <th>Dealer Name</th>
              <th>City</th>
              <th>Address</th>
              <th>Zip</th>
              <th>
                <label htmlFor="state" className="visually-hidden">Filter by State</label>
                <select
                  name="state"
                  id="state"
                  value={selectedState || "All"}
                  onChange={(e) => filterDealers(e.target.value)}
                >
                  <option value="All">All States</option>
                  {states.map((state) => (
                    <option key={state} value={state}>{state}</option>
                  ))}
                  {routeState && !states.includes(routeState) && (
                    <option value={routeState}>{routeState}</option>
                  )}
                </select>
              </th>
              {isLoggedIn && <th>Review Dealer</th>}
            </tr>
          </thead>
          <tbody>
            {loading && (
              <tr><td colSpan={isLoggedIn ? 7 : 6}>Loading dealerships...</td></tr>
            )}
            {!loading && dealersList.length === 0 && (
              <tr><td colSpan={isLoggedIn ? 7 : 6}>No dealerships found.</td></tr>
            )}
            {!loading && dealersList.map((dealer) => (
              <tr key={dealer.id}>
                <td>{dealer.id}</td>
                <td><a href={`/dealer/${dealer.id}`}>{dealer.full_name}</a></td>
                <td>{dealer.city}</td>
                <td>{dealer.address}</td>
                <td>{dealer.zip}</td>
                <td>{dealer.state}</td>
                {isLoggedIn && (
                  <td>
                    <a href={`/postreview/${dealer.id}`}>
                      <img src={review_icon} className="review_icon" alt="Post Review" />
                    </a>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Dealers;
