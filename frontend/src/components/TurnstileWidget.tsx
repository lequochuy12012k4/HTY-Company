import { forwardRef } from "react";
import { Turnstile, type TurnstileInstance } from "@marsidev/react-turnstile";
import { useTheme } from "../context/ThemeContext";

interface Props {
  onVerify: (token: string) => void;
  onExpireOrError: () => void;
}

const SITE_KEY = import.meta.env.VITE_TURNSTILE_SITE_KEY || "";

const TurnstileWidget = forwardRef<TurnstileInstance | null, Props>(
  ({ onVerify, onExpireOrError }, ref) => {
    const { resolvedTheme } = useTheme();

    if (!SITE_KEY) return null;

    return (
      <div className="pt-1">
        <Turnstile
          ref={ref}
          siteKey={SITE_KEY}
          onSuccess={onVerify}
          onExpire={onExpireOrError}
          onError={onExpireOrError}
          options={{
            theme: resolvedTheme,
            language: "vi",
            size: "flexible",
          }}
        />
      </div>
    );
  }
);

TurnstileWidget.displayName = "TurnstileWidget";
export default TurnstileWidget;