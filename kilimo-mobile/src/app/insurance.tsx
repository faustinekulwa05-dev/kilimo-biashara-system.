import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, FlatList, ActivityIndicator, TextInput, TouchableOpacity, Alert, ScrollView } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

export default function Insurance() {
  const [policies, setPolicies] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [groupId, setGroupId] = useState('');
  const [cropType, setCropType] = useState('');
  const [area, setArea] = useState('');
  const [sumInsured, setSumInsured] = useState('');

  const loadInsurance = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await fetch('http://172.17.12.238:8000/insurance', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      if (Array.isArray(data)) setPolicies(data);
    } catch (error) {
      console.error('Hitilafu:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadInsurance();
  }, []);

  const applyInsurance = async () => {
    if (!groupId || !cropType || !area || !sumInsured) {
      Alert.alert('Hitilafu', 'Jaza sehemu zote');
      return;
    }
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await fetch('http://172.17.12.238:8000/insurance/apply', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
        body: JSON.stringify({
          group_id: parseInt(groupId),
          crop_type: cropType,
          area_hectares: parseFloat(area),
          sum_insured: parseFloat(sumInsured),
          start_date: new Date().toISOString().split('T')[0],
          end_date: new Date(new Date().setFullYear(new Date().getFullYear() + 1)).toISOString().split('T')[0]
        })
      });
      const data = await response.json();
      Alert.alert(response.ok ? 'Hongera!' : 'Kosa', data.message || data.detail);
      if (response.ok) {
        setGroupId(''); setCropType(''); setArea(''); setSumInsured('');
        loadInsurance();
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
      <Text style={styles.title}>🛡️ Bima ya Mazao</Text>

      {/* FOMU YA KUOMBA BIMA */}
      <View style={styles.form}>
        <Text style={styles.formTitle}>➕ Omba Bima Mpya</Text>
        <TextInput style={styles.input} placeholder="Group ID" value={groupId} onChangeText={setGroupId} keyboardType="numeric" />
        <TextInput style={styles.input} placeholder="Aina ya Zao" value={cropType} onChangeText={setCropType} />
        <TextInput style={styles.input} placeholder="Eneo (Hektari)" value={area} onChangeText={setArea} keyboardType="numeric" />
        <TextInput style={styles.input} placeholder="Kiasi cha Bima (TZS)" value={sumInsured} onChangeText={setSumInsured} keyboardType="numeric" />
        <TouchableOpacity style={styles.button} onPress={applyInsurance}>
          <Text style={styles.buttonText}>OMBA BIMA</Text>
        </TouchableOpacity>
      </View>

      {/* ORODHA YA BIMA */}
      <Text style={styles.subtitle}>Bima Zangu</Text>
      <FlatList
        data={policies}
        keyExtractor={(item) => item.policy_id.toString()}
        renderItem={({ item }) => (
          <View style={styles.card}>
            <Text style={styles.policyCrop}>{item.crop_type}</Text>
            <Text style={styles.policyInfo}>Eneo: {item.area_hectares} ha | Bima: TZS {item.sum_insured}</Text>
            <Text style={styles.policyInfo}>Premium: TZS {item.premium_amount}</Text>
            <Text style={styles.policyStatus}>Hali: {item.status}</Text>
          </View>
        )}
      />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 20, backgroundColor: '#e8f5e9',paddingTop:90 },
  title: { fontSize: 28, fontWeight: 'bold', color: '#2c7a2c', marginBottom: 20 },
  form: { backgroundColor: 'white', padding: 20, borderRadius: 15, marginBottom: 20 },
  formTitle: { fontSize: 19, fontWeight: 'bold', color: '#1a1a2e', marginBottom: 10 },
  input: { backgroundColor: '#f5f5f5', padding: 12, borderRadius: 8, marginBottom: 10 },
  button: { backgroundColor: '#2c7a2c', padding: 15, borderRadius: 8, alignItems: 'center' },
  buttonText: { color: 'white', fontWeight: 'bold' },
  subtitle: { fontSize: 18, fontWeight: 'bold', color: '#1a1a2e', marginBottom: 10 },
  card: { backgroundColor: 'white', padding: 15, borderRadius: 10, marginBottom: 10 },
  policyCrop: { fontSize: 16, fontWeight: 'bold', color: '#2c7a2c' },
  policyInfo: { fontSize: 12, color: '#555', marginTop: 3 },
  policyStatus: { fontSize: 12, fontWeight: 'bold', marginTop: 3 }
});