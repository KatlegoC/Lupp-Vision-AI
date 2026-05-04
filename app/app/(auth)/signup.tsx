import { Link, router } from "expo-router";
import React from "react";
import { StyleSheet, Text, View } from "react-native";
import { BrandHeader, ButtonPrimary, Card, Container, FocusableInput, Screen, Sub, Title, palette } from "../../src/components/ui";
import { supabase } from "../../src/lib/supabase";

export default function SignupScreen() {
  const [name, setName] = React.useState("");
  const [email, setEmail] = React.useState("");
  const [password, setPassword] = React.useState("");
  const [error, setError] = React.useState<string | null>(null);
  const [loading, setLoading] = React.useState(false);

  const signup = async () => {
    setError(null);
    if (!name.trim() || !email.trim() || !password.trim()) {
      setError("Fill in all fields.");
      return;
    }
    try {
      setLoading(true);
      const { error } = await supabase.auth.signUp({
        email: email.trim(),
        password,
        options: {
          data: { name: name.trim() },
        },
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
        <Title>Create account</Title>
        <Sub>Use your email to sign in across devices.</Sub>

        <Card>
          <Text style={styles.label}>Name</Text>
          <FocusableInput value={name} onChangeText={setName} autoCapitalize="words" placeholder="Your name" />
          <Text style={styles.label}>Email</Text>
          <FocusableInput value={email} onChangeText={setEmail} autoCapitalize="none" keyboardType="email-address" placeholder="you@company.com" />
          <Text style={styles.label}>Password</Text>
          <FocusableInput value={password} onChangeText={setPassword} secureTextEntry placeholder="Create a password" />
          {error ? <Text style={styles.error}>{error}</Text> : null}
          <ButtonPrimary label={loading ? "Creating…" : "Create account"} onPress={signup} />
        </Card>

        <Text style={styles.footer}>
          Already have an account?{" "}
          <Link href="/(auth)/login" style={styles.link}>
            Log in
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

