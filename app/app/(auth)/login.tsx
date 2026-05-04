import { Link, router } from "expo-router";
import React from "react";
import { StyleSheet, Text, View } from "react-native";
import { BrandHeader, ButtonGhost, ButtonPrimary, Card, Container, FocusableInput, Screen, Sub, Title, palette } from "../../src/components/ui";
import { supabase } from "../../src/lib/supabase";

export default function LoginScreen() {
  const [email, setEmail] = React.useState("");
  const [password, setPassword] = React.useState("");
  const [error, setError] = React.useState<string | null>(null);
  const [loading, setLoading] = React.useState(false);

  const login = async () => {
    setError(null);
    if (!email.trim() || !password.trim()) {
      setError("Enter email and password.");
      return;
    }
    try {
      setLoading(true);
      const { error } = await supabase.auth.signInWithPassword({
        email: email.trim(),
        password,
      });
      if (error) {
        setError(error.message);
        return;
      }
      router.replace("/(setup)/type");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Screen>
      <Container>
        <BrandHeader eyebrow="Account" />
        <Title>Log in</Title>
        <Sub>Sign in to continue setup and view your dashboard.</Sub>

        <Card>
          <Text style={styles.label}>Email</Text>
          <FocusableInput value={email} onChangeText={setEmail} autoCapitalize="none" keyboardType="email-address" placeholder="you@company.com" />
          <Text style={styles.label}>Password</Text>
          <FocusableInput value={password} onChangeText={setPassword} secureTextEntry placeholder="••••••••" />
          {error ? <Text style={styles.error}>{error}</Text> : null}
          <ButtonPrimary label={loading ? "Logging in…" : "Log in"} onPress={login} />
          <ButtonGhost
            label="Skip sign-in (demo)"
            onPress={() => router.replace("/(setup)/type")}
          />
        </Card>

        <Text style={styles.footer}>
          Don’t have an account?{" "}
          <Link href="/(auth)/signup" style={styles.link}>
            Create one
          </Link>
        </Text>
      </Container>
    </Screen>
  );
}

const styles = StyleSheet.create({
  label: { color: "rgba(255,255,255,0.62)", fontSize: 12, fontWeight: "800", marginTop: 2 },
  error: { color: "#fca5a5", fontSize: 12, fontWeight: "700", marginTop: 2 },
  footer: { marginTop: 6, color: "rgba(255,255,255,0.65)", fontSize: 13 },
  link: { color: palette.emerald, fontWeight: "900" },
});

