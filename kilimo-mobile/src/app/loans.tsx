import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, FlatList, ActivityIndicator, TextInput, TouchableOpacity, Alert, RefreshControl, ScrollView } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

export default function Loans() {
  const [loans, setLoans] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [groupId, setGroupId] = useState('');
  const [amount, setAmount] = useState('');
  const [months, setMonths] = useState('');

  const loadLoans = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await fetch('http://172.17.12.238:8000/loans', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      if (Array.isArray(data)) setLoans(data);
    } catch (error) {
      console.error('Hitilafu:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadLoans();
  }, []);

  const applyLoan = async () => {
    if (!groupId || !amount || !months) {
      Alert.alert('Hitilafu', 'Weka Group ID, Kiasi, na Muda');
      return;
    }
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await fetch('http://172.17.12.238:8000/loans/apply', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
        body: JSON.stringify({
          group_id: parseInt(groupId),
          amount: parseFloat(amount),
          duration_months: parseInt(months),
          interest_rate: 5.0
        })
      });
      const data = await response.json();
      Alert.alert(response.ok ? 'Hongera!' : 'Kosa', data.message || data.detail);
      if (response.ok) {
        setGroupId(''); setAmount(''); setMonths('');
        loadLoans();
      }
    } catch (error) {
      Alert.alert('Hitilafu', 'Mtandao umefeli');
    }
  };

  if (loading) {
    return <ActivityIndicator size="large" color="#2c7a2c" style={{ flex: 1 }} />;
  }

  return (
    <ScrollView style={styles.container}>
      <Text style={styles.title}>🏦 Mikopo</Text>

      {/* FOMU YA KUOMBA */}
      <View style={styles.form}>
        <Text style={styles.formTitle}>➕ Omba Mkopo Mpya</Text>
        <TextInput style={styles.input} placeholder="Group ID" value={groupId} onChangeText={setGroupId} keyboardType="numeric" />
        <TextInput style={styles.input} placeholder="Kiasi (TZS)" value={amount} onChangeText={setAmount} keyboardType="numeric" />
        <TextInput style={styles.input} placeholder="Muda (Miezi)" value={months} onChangeText={setMonths} keyboardType="numeric" />
        <TouchableOpacity style={styles.button} onPress={applyLoan}>
          <Text style={styles.buttonText}>OMBA MKOPO</Text>
        </TouchableOpacity>
      </View>

      {/* ORODHA YA MIKOPO */}
      <Text style={styles.subtitle}>Mikopo Yangu</Text>
      <FlatList
        data={loans}
        keyExtractor={(item) => item.loan_id.toString()}
        renderItem={({ item }) => (
          <View style={styles.card}>
            <Text style={styles.loanAmount}>TZS {item.amount}</Text>
            <Text style={styles.loanInfo}>Muda: {item.duration_months} miezi | Riba: {item.interest_rate}%</Text>
            <Text style={styles.loanStatus}>Hali: {item.status}</Text>
          </View>
        )}
      />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 20, backgroundColor: '#e8f5e9',paddingTop:80 },
  title: { fontSize: 28, fontWeight: 'bold', color: '#2c7a2c', marginBottom: 20 },
  form: { backgroundColor: 'white', padding: 20, borderRadius: 15, marginBottom: 20 },
  formTitle: { fontSize: 19, fontWeight: 'bold', color: '#1a1a2e', marginBottom: 10 },
  input: { backgroundColor: '#f5f5f5', padding: 19, borderRadius: 8, marginBottom: 20 },
  button: { backgroundColor: '#2c7a2c', padding: 15, borderRadius: 8, alignItems: 'center' },
  buttonText: { color: 'white', fontWeight: 'bold' },
  subtitle: { fontSize: 18, fontWeight: 'bold', color: '#1a1a2e', marginBottom: 10 },
  card: { backgroundColor: 'white', padding: 15, borderRadius: 10, marginBottom: 10 },
  loanAmount: { fontSize: 18, fontWeight: 'bold', color: '#2c7a2c' },
  loanInfo: { fontSize: 18, color: '#555', marginTop: 5 },
  loanStatus: { fontSize: 12, fontWeight: 'bold', marginTop: 5 }
});