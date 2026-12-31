import React, { useState, useEffect } from 'react';
import { View, Text, TextInput, TouchableOpacity, StyleSheet, Alert, ScrollView, SafeAreaView, Modal, FlatList } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

export default function Harvests() {
  const [cropType, setCropType] = useState('');
  const [quantity, setQuantity] = useState('');
  const [quality, setQuality] = useState('A');
  const [groupId, setGroupId] = useState('');
  const [groups, setGroups] = useState<any[]>([]);
  const [modalVisible, setModalVisible] = useState(false);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadGroups();
  }, []);

  const loadGroups = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await fetch('http://172.17.12.238:8000/groups', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      if (Array.isArray(data)) setGroups(data);
    } catch (error) {
      console.error('Hitilafu:', error);
    }
  };

  const handleSubmit = async () => {
    if (!cropType || !quantity || !groupId) {
      Alert.alert('Hitilafu', 'Weka zao, kiasi, na chagua kikundi');
      return;
    }
    setLoading(true);
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await fetch('http://172.17.12.238:8000/harvests/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          group_id: parseInt(groupId),
          crop_type: cropType,
          quantity_kg: parseFloat(quantity),
          quality_grade: quality,
          harvest_date: new Date().toISOString().split('T')[0]
        })
      });
      const data = await response.json();
      if (response.ok) {
        Alert.alert('Hongera!', 'Mavuno yamesajiliwa kwa mafanikio!');
        setCropType('');
        setQuantity('');
        setGroupId('');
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
        <Text style={styles.title}>🌾 Sajili Mavuno</Text>

        {/* DROPDOWN YA VIKUNDI */}
        <Text style={styles.label}>Chagua Kikundi:</Text>
        <TouchableOpacity style={styles.dropdown} onPress={() => setModalVisible(true)}>
          <Text style={styles.dropdownText}>
            {groupId ? groups.find(g => g.group_id.toString() === groupId)?.group_name || `Kikundi #${groupId}` : 'Chagua Kikundi...'}
          </Text>
        </TouchableOpacity>

        <Modal visible={modalVisible} transparent animationType="slide">
          <View style={styles.modalContainer}>
            <View style={styles.modalContent}>
              <Text style={styles.modalTitle}>Chagua Kikundi</Text>
              <FlatList
                data={groups}
                keyExtractor={(item) => item.group_id.toString()}
                renderItem={({ item }) => (
                  <TouchableOpacity
                    style={styles.modalItem}
                    onPress={() => {
                      setGroupId(item.group_id.toString());
                      setModalVisible(false);
                    }}
                  >
                    <Text style={styles.modalItemText}>{item.group_name} ({item.district})</Text>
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
        <TextInput
          style={styles.input}
          placeholder="Mfano: Alizeti, Mahindi"
          value={cropType}
          onChangeText={setCropType}
        />

        <Text style={styles.label}>Kiasi (kg):</Text>
        <TextInput
          style={styles.input}
          placeholder="Mfano: 500"
          value={quantity}
          onChangeText={setQuantity}
          keyboardType="numeric"
        />

        <Text style={styles.label}>Ubora:</Text>
        <View style={styles.qualityRow}>
          {['A', 'B', 'C'].map((q) => (
            <TouchableOpacity
              key={q}
              style={[styles.qualityBtn, quality === q && styles.qualityBtnActive]}
              onPress={() => setQuality(q)}
            >
              <Text style={[styles.qualityText, quality === q && styles.qualityTextActive]}>{q}</Text>
            </TouchableOpacity>
          ))}
        </View>

        <TouchableOpacity style={styles.button} onPress={handleSubmit} disabled={loading}>
          <Text style={styles.buttonText}>{loading ? 'Inatuma...' : 'SAJILI MAVUNO'}</Text>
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
  qualityRow: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 20 },
  qualityBtn: { flex: 1, padding: 15, backgroundColor: 'white', borderRadius: 10, marginHorizontal: 5, alignItems: 'center', borderWidth: 1, borderColor: '#ccc' },
  qualityBtnActive: { backgroundColor: '#2c7a2c', borderColor: '#2c7a2c' },
  qualityText: { fontSize: 16, fontWeight: 'bold', color: '#555' },
  qualityTextActive: { color: 'white' },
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