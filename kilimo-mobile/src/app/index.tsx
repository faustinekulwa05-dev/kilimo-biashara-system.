import React, { useState } from 'react';
import { useRouter } from 'expo-router';
import { View, Text, TextInput, TouchableOpacity, StyleSheet, Alert, Image, KeyboardAvoidingView, Platform, ScrollView } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

export default function Index() {
  const router = useRouter();
  const [phone, setPhone] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);

  const handleLogin = async () => {
    if (!phone || !password) {
      Alert.alert('Hitilafu', 'Weka namba ya simu na neno la siri');
      return;
    }
    try {
      const response = await fetch('http://172.17.12.238:8000/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: `username=${phone}&password=${password}`
      });
      const data = await response.json();
      if (response.ok) {
        await AsyncStorage.setItem('token', data.access_token);
        await AsyncStorage.setItem('role', data.role);
        router.push('/home');
      } else {
        Alert.alert('Kosa', data.detail || 'Imeshindikana');
      }
    } catch (error) {
      Alert.alert('Hitilafu', 'Mtandao umefeli');
    }
  };

  return (
    <KeyboardAvoidingView 
      style={styles.container} 
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <ScrollView contentContainerStyle={styles.scrollContainer}>
        
        {/* HEADER YA KIJANI */}
        <View style={styles.header}>
          <Text style={styles.headerTitle}>AgriNet</Text>
          <Text style={styles.headerSubtitle}>Login</Text>
        </View>

        {/* KADI NYEUPE */}
        <View style={styles.card}>
          
          {/* LOGO / PICHA */}
          <View style={styles.logoContainer}>
            <Text style={styles.logo}>🌱</Text>
            <Text style={styles.logoText}>AgriNet</Text>
            <Text style={styles.logoSub}>Kilimo Biashara Tanzania</Text>
          </View>

          <Text style={styles.welcome}>Karibu Tena</Text>
          <Text style={styles.welcomeSub}>Ingia kwenye akaunti yako</Text>

          {/* INPUT YA NAMBA YA SIMU */}
          <View style={styles.inputContainer}>
            <View style={styles.iconCircle}>
              <Text style={styles.iconText}>📱</Text>
            </View>
            <TextInput
              style={styles.input}
              placeholder="Namba ya Simu au NIDA"
              value={phone}
              onChangeText={setPhone}
              keyboardType="phone-pad"
              placeholderTextColor="#999"
            />
          </View>

          {/* INPUT YA NENO LA SIRI */}
          <View style={styles.inputContainer}>
            <Text style={styles.lockIcon}>🔒</Text>
            <TextInput
              style={styles.input}
              placeholder="Neno la Siri"
              value={password}
              onChangeText={setPassword}
              secureTextEntry={!showPassword}
              placeholderTextColor="#999"
            />
            <TouchableOpacity onPress={() => setShowPassword(!showPassword)}>
              <Text style={styles.eyeIcon}>{showPassword ? '👁️' : '👁️‍🗨️'}</Text>
            </TouchableOpacity>
          </View>

          {/* KITUFE CHA LOGIN */}
          <TouchableOpacity style={styles.button} onPress={handleLogin}>
            <Text style={styles.buttonText}>INGIA  →</Text>
          </TouchableOpacity>

          {/* LINK YA KUJISAJILI */}
          <TouchableOpacity onPress={() => {}}>
            <Text style={styles.registerText}>Huna akaunti? <Text style={styles.registerLink}>Jisajili</Text></Text>
          </TouchableOpacity>
        </View>

        {/* FOOTER */}
        <View style={styles.footer}>
          <Text style={styles.footerText}>🔒 AgriNet Wallet</Text>
          <Text style={styles.footerBrand}>AgriNet</Text>
        </View>

      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#2c7a2c' },
  scrollContainer: { flexGrow: 1, justifyContent: 'space-between' },
  
  // HEADER YA KIJANI
  header: { paddingTop: 50, paddingHorizontal: 25, paddingBottom: 20 },
  headerTitle: { fontSize: 24, fontWeight: 'bold', color: 'white' },
  headerSubtitle: { fontSize: 32, fontWeight: 'bold', color: 'white', marginTop: 10 },
  
  // KADI NYEUPE
  card: { 
    backgroundColor: 'white', 
    borderTopLeftRadius: 30, 
    borderTopRightRadius: 30, 
    paddingHorizontal: 25, 
    paddingVertical: 30,
    flex: 1,
    minHeight: '75%'
  },
  
  // LOGO
  logoContainer: { alignItems: 'center', marginBottom: 20 },
  logo: { fontSize: 60 },
  logoText: { fontSize: 28, fontWeight: 'bold', color: '#2c7a2c' },
  logoSub: { fontSize: 12, color: '#555', marginTop: 2 },
  
  // MAANDISHI YA KARIBU
  welcome: { fontSize: 22, fontWeight: 'bold', color: '#1a1a2e', textAlign: 'center' },
  welcomeSub: { fontSize: 14, color: '#777', textAlign: 'center', marginBottom: 25 },
  
  // INPUT
  inputContainer: { 
    flexDirection: 'row', 
    alignItems: 'center', 
    backgroundColor: '#f5f5f5', 
    borderRadius: 15, 
    paddingHorizontal: 15, 
    marginBottom: 15,
    borderWidth: 1,
    borderColor: '#e0e0e0'
  },
  iconCircle: { 
    width: 40, 
    height: 40, 
    borderRadius: 20, 
    backgroundColor: '#2c7a2c', 
    justifyContent: 'center', 
    alignItems: 'center',
    marginRight: 10
  },
  iconText: { fontSize: 18, color: 'white' },
  lockIcon: { fontSize: 20, marginRight: 10, color: '#2c7a2c' },
  input: { flex: 1, paddingVertical: 15, fontSize: 16, color: '#1a1a2e' },
  eyeIcon: { fontSize: 20, color: '#777' },
  
  // KITUFE CHA LOGIN
  button: { 
    backgroundColor: '#2c7a2c', 
    paddingVertical: 18, 
    borderRadius: 15, 
    alignItems: 'center', 
    marginTop: 10,
    marginBottom: 15,
    shadowColor: '#2c7a2c',
    shadowOpacity: 0.3,
    shadowRadius: 10,
    elevation: 5
  },
  buttonText: { color: 'white', fontSize: 18, fontWeight: 'bold' },
  
  // KUJISAJILI
  registerText: { textAlign: 'center', color: '#777', fontSize: 14 },
  registerLink: { color: '#2c7a2c', fontWeight: 'bold' },
  
  // FOOTER
  footer: { alignItems: 'center', paddingVertical: 20 },
  footerText: { color: 'white', fontSize: 12 },
  footerBrand: { color: 'white', fontSize: 16, fontWeight: 'bold', marginTop: 5 }
});