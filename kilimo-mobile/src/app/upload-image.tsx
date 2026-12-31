import React, { useState } from 'react';
import { View, Text, TextInput, TouchableOpacity, StyleSheet, Alert, Image, ScrollView, SafeAreaView } from 'react-native';
import * as ImagePicker from 'expo-image-picker';
import AsyncStorage from '@react-native-async-storage/async-storage';

export default function UploadImage() {
  const [farmId, setFarmId] = useState('');
  const [image, setImage] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const pickImage = async () => {
    const { status } = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (status !== 'granted') {
      Alert.alert('Ruhusa', 'Tafadhali ruhusu app kufikia picha');
      return;
    }

    const result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ImagePicker.MediaTypeOptions.Images,
      allowsEditing: true,
      aspect: [4, 3],
      quality: 0.8,
    });

    if (!result.canceled) {
      setImage(result.assets[0].uri);
    }
  };

  const takePhoto = async () => {
    const { status } = await ImagePicker.requestCameraPermissionsAsync();
    if (status !== 'granted') {
      Alert.alert('Ruhusa', 'Tafadhali ruhusu app kufikia kamera');
      return;
    }

    const result = await ImagePicker.launchCameraAsync({
      allowsEditing: true,
      aspect: [4, 3],
      quality: 0.8,
    });

    if (!result.canceled) {
      setImage(result.assets[0].uri);
    }
  };

  const uploadImage = async () => {
    if (!farmId || !image) {
      Alert.alert('Hitilafu', 'Weka Farm ID na chagua picha');
      return;
    }
    setLoading(true);
    try {
      const token = await AsyncStorage.getItem('token');
      
      const formData = new FormData();
      formData.append('file', {
        uri: image,
        name: 'farm.jpg',
        type: 'image/jpeg',
      } as any);

      const response = await fetch(`http://172.17.12.238:8000/farms/${farmId}/upload-image`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'multipart/form-data',
        },
        body: formData,
      });
      const data = await response.json();
      if (response.ok) {
        Alert.alert('Hongera!', 'Picha imepakiwa kwa mafanikio!');
        setFarmId('');
        setImage(null);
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
        <Text style={styles.title}>📸 Pakia Picha ya Shamba</Text>

        <Text style={styles.label}>Farm ID:</Text>
        <TextInput
          style={styles.input}
          placeholder="Weka Farm ID (mfano 1)"
          value={farmId}
          onChangeText={setFarmId}
          keyboardType="numeric"
        />

        <View style={styles.buttonRow}>
          <TouchableOpacity style={styles.pickBtn} onPress={pickImage}>
            <Text style={styles.pickBtnText}>🖼️ Chagua Picha</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.pickBtn} onPress={takePhoto}>
            <Text style={styles.pickBtnText}>📷 Piga Picha</Text>
          </TouchableOpacity>
        </View>

        {image && (
          <View style={styles.imageContainer}>
            <Image source={{ uri: image }} style={styles.image} />
          </View>
        )}

        <TouchableOpacity style={styles.button} onPress={uploadImage} disabled={loading}>
          <Text style={styles.buttonText}>{loading ? 'Inapakia...' : 'PAKIA PICHA'}</Text>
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
  buttonRow: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 15 },
  pickBtn: { flex: 1, backgroundColor: '#ff9800', padding: 15, borderRadius: 10, alignItems: 'center', marginHorizontal: 5 },
  pickBtnText: { color: 'white', fontWeight: 'bold', fontSize: 14 },
  imageContainer: { alignItems: 'center', marginBottom: 15 },
  image: { width: 200, height: 200, borderRadius: 10 },
  button: { backgroundColor: '#2c7a2c', padding: 18, borderRadius: 10, alignItems: 'center', marginTop: 10 },
  buttonText: { color: 'white', fontSize: 16, fontWeight: 'bold' }
});