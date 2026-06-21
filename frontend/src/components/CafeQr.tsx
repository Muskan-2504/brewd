import { useEffect, useState } from "react";

import { api, getToken } from "../api/client";

export function CafeQr() {
  const [src, setSrc] = useState<string | null>(null);

  useEffect(() => {
    let objectUrl: string | null = null;
    fetch(`${api.apiUrl}/tenant/qr`, {
      headers: { Authorization: `Bearer ${getToken() ?? ""}` },
    })
      .then((r) => (r.ok ? r.blob() : Promise.reject(new Error("qr"))))
      .then((blob) => {
        objectUrl = URL.createObjectURL(blob);
        setSrc(objectUrl);
      })
      .catch(() => undefined);
    return () => {
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, []);

  return src ? (
    <img className="qr" src={src} alt="Café QR code" />
  ) : (
    <p className="muted">Loading…</p>
  );
}
