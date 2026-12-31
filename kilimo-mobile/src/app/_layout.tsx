import { Stack } from 'expo-router';

export default function RootLayout() {
  return (
    <Stack screenOptions={{ headerShown: false }}>
      <Stack.Screen name="index" />
      <Stack.Screen name="home" />
      <Stack.Screen name="harvests" />
      <Stack.Screen name="prices" />
      <Stack.Screen name="loans" />
      <Stack.Screen name="insurance" />
      <Stack.Screen name="groups" />
      <Stack.Screen name="messages" />
      <Stack.Screen name="farms" />
      <Stack.Screen name="contracts" />
      <Stack.Screen name="reports" />
      <Stack.Screen name="register-farm" />
      <Stack.Screen name="upload-image" />
    </Stack>
  );
}