import React, { useState, useEffect } from 'react';
import { View, Text, TextInput, TouchableOpacity, StyleSheet, Alert, ScrollView, SafeAreaView, Modal, FlatList } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import * as Location from 'expo-location';

export default function RegisterFarm() {
  const [users, setUsers] = useState<any[]>([]);
  const [selectedUserId, setSelectedUserId] = useState('');
  const [cropType, setCropType] = useState('');
  const [sizeHectares, setSizeHectares] = useState('');
  const [latitude, setLatitude] = useState('');
  const [longitude, setLongitude] = useState('');
  const [modalVisible, setModalVisible] = useState(false);
  const [loading, setLoading] = useState(false);
  const [locationLoading, setLocationLoading] = useState(false);

  useEffect(() => {
    loadFarmers();
  }, []);

  const loadFarmers = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await fetch('http://172.17.12.238:8000/users', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      if (Array.isArray(data)) {
        setUsers(data.filter((u: any) => u.role === 'farmer'));
      }
    } catch (error) {
      console.error('Hitilafu:', error);
    }
  };

  const getLocation = async () => {
    setLocationLoading(true);
    try {
      const { status } = await Location.requestForegroundPermissionsAsync();
      if (status !== 'granted') {
        Alert.alert('Ruhusa', 'Tafadhali ruhusu app kutumia GPS');
        setLocationLoading(false);
        return;
      }
      const loc = await Location.getCurrentPositionAsync({});
      setLatitude(loc.coords.latitude.toString());
      setLongitude(loc.coords.longitude.toString());
      Alert.alert('GPS Imepatikana', `Lat: ${loc.coords.latitude}\nLon: ${loc.coords.longitude}`);
    } catch (error) {
      Alert.alert('Hitilafu', 'Imeshindikana kupata GPS');
    } finally {
      setLocationLoading(false);
    }
  };

  const handleSubmit = async () => {
    if (!selectedUserId || !cropType || !sizeHectares || !latitude || !longitude) {
      Alert.alert('Hitilafu', 'Jaza sehemu zote');
      return;
    }
    setLoading(true);
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await fetch('http://172.17.12.238:8000/farms/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          user_id: parseInt(selectedUserId),
          crop_type: cropType,
          size_hectares: parseFloat(sizeHectares),
          latitude: parseFloat(latitude),
          longitude: parseFloat(longitude)
        })
      });
      const data = await response.json();
      if (response.ok) {
        Alert.alert('Hongera!', 'Shamba limesajiliwa kwa mafanikio!');
        setSelectedUserId(''); setCropType(''); setSizeHectares(''); setLatitude(''); setLongitude('');
      } else {
        Alert.alert('Kosa', data.detail || 'Imeshindikana');
      }
    } catch (error) {
      Alert.alert('Hitilafu', 'Mtandao umefeli');
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.safe}>
      <ScrollView contentContainerStyle={styles.container}>
        <Text style={styles.title}>🌍 Sajili Shamba</Text>

        <Text style={styles.label}>Chagua Mkulima:</Text>
        <TouchableOpacity style={styles.dropdown} onPress={() => setModalVisible(true)}>
          <Text style={styles.dropdownText}>
            {selectedUserId ? users.find(u => u.user_id.toString() === selectedUserId)?.first_name + ' ' + users.find(u => u.user_id.toString() === selectedUserId)?.last_name : 'Chagua Mkulima...'}
          </Text>
        </TouchableOpacity>

        <Modal visible={modalVisible} transparent animationType="slide">
          <View style={styles.modalContainer}>
            <View style={styles.modalContent}>
              <Text style={styles.modalTitle}>Chagua Mkulima</Text>
              <FlatList
                data={users}
                keyExtractor={(item) => item.user_id.toString()}
                renderItem={({ item }) => (
                  <TouchableOpacity style={styles.modalItem} onPress={() => { setSelectedUserId(item.user_id.toString()); setModalVisible(false); }}>
                    <Text style={styles.modalItemText}>{item.first_name} {item.last_name} ({item.phone_number})</Text>
                  </TouchableOpacity>
                )}
              />
              <TouchableOpacity style={styles.closeBtn} onPress={() => setModalVisible(false)}>
                <Text style={styles.closeBtnText}>Funga</Text>
              </TouchableOpacity>
            </View>
          </View>
        </Modal>

        <Text style={styles.label}>Aina ya Zao:</Text>
        <TextInput style={styles.input} placeholder="Mfano: Alizeti" value={cropType} onChangeText={setCropType} />

        <Text style={styles.label}>Eneo (Hektari):</Text>
        <TextInput style={styles.input} placeholder="Mfano: 2.5" value={sizeHectares} onChangeText={setSizeHectares} keyboardType="numeric" />

        {/* GPS LIVE */}
        <TouchableOpacity style={styles.gpsBtn} onPress={getLocation} disabled={locationLoading}>
          <Text style={styles.gpsBtnText}>{locationLoading ? 'Inatafuta GPS...' : '📍 Chukua GPS (Mahali Ulipo)'}</Text>
        </TouchableOpacity>

        {latitude !== '' && longitude !== '' && (
          <View style={styles.gpsInfo}>
            <Text style={styles.gpsText}>Latitude: {latitude}</Text>
            <Text style={styles.gpsText}>Longitude: {longitude}</Text>
          </View>
        )}

        <TouchableOpacity style={styles.button} onPress={handleSubmit} disabled={loading}>
          <Text style={styles.buttonText}>{loading ? 'Inatuma...' : 'SAJILI SHAMBA'}</Text>
        </TouchableOpacity>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: '#e8f5e9', paddingTop: 40 },
  container: { padding: 20 },
  title: { fontSize: 28, fontWeight: 'bold', color: '#2c7a2c', marginBottom: 20 },
  label: { fontSize: 14, fontWeight: 'bold', color: '#1a1a2e', marginBottom: 5, marginTop: 10 },
  input: { backgroundColor: 'white', padding: 15, borderRadius: 10, borderWidth: 1, borderColor: '#ccc', marginBottom: 10 },
  dropdown: { backgroundColor: 'white', padding: 15, borderRadius: 10, borderWidth: 1, borderColor: '#ccc', marginBottom: 10 },
  dropdownText: { color: '#555' },
  gpsBtn: { backgroundColor: '#ff9800', padding: 15, borderRadius: 10, alignItems: 'center', marginVertical: 10 },
  gpsBtnText: { color: 'white', fontWeight: 'bold', fontSize: 16 },
  gpsInfo: { backgroundColor: 'white', padding: 15, borderRadius: 10, marginBottom: 10 },
  gpsText: { fontSize: 14, color: '#555' },
  button: { backgroundColor: '#2c7a2c', padding: 18, borderRadius: 10, alignItems: 'center', marginTop: 10 },
  buttonText: { color: 'white', fontSize: 16, fontWeight: 'bold' },
  modalContainer: { flex: 1, justifyContent: 'center', backgroundColor: 'rgba(0,0,0,0.5)', padding: 20 },
  modalContent: { backgroundColor: 'white', borderRadius: 15, padding: 20, maxHeight: '70%' },
  modalTitle: { fontSize: 18, fontWeight: 'bold', color: '#2c7a2c', marginBottom: 15 },
  modalItem: { padding: 15, borderBottomWidth: 1, borderBottomColor: '#eee' },
  modalItemText: { fontSize: 16, color: '#1a1a2e' },
  closeBtn: { marginTop: 15, padding: 15, backgroundColor: '#2c7a2c', borderRadius: 10, alignItems: 'center' },
  closeBtnText: { color: 'white', fontWeight: 'bold' }
});