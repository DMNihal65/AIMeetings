import { useState, useCallback } from 'react'
import { 
  Card, 
  Upload as AntUpload, 
  Button, 
  Progress, 
  Typography, 
  Space, 
  Row, 
  Col,
  Alert,
  Divider,
  message
} from 'antd'
import { 
  InboxOutlined,
  UploadOutlined,
  ArrowLeftOutlined,
  CheckCircleOutlined,
  LoadingOutlined,
  ExclamationCircleOutlined,
  FileOutlined,
  PlayCircleOutlined
} from '@ant-design/icons'
import useMeetingStore from '@/stores/meetingStore'

const { Title, Paragraph, Text } = Typography
const { Dragger } = AntUpload

const FileUpload = ({ onBack, onSuccess, onRefreshDashboard }) => {
  const [file, setFile] = useState(null)
  
  const { 
    uploadFile, 
    isUploading, 
    uploadProgress, 
    currentMeeting,
    error 
  } = useMeetingStore()

  const allowedTypes = ['audio/mpeg', 'audio/wav', 'audio/aac', 'video/mp4', 'video/avi', 'video/mov']
  const maxSize = 100 * 1024 * 1024 // 100MB

  const validateFile = (file) => {
    if (file.size > maxSize) {
      message.error('File too large. Maximum size is 100MB.')
      return false
    }

    if (!allowedTypes.includes(file.type)) {
      message.error('Unsupported file type. Please upload audio or video files.')
      return false
    }

    return true
  }

  const uploadProps = {
    name: 'file',
    multiple: false,
    accept: 'audio/*,video/*',
    beforeUpload: (file) => {
      if (validateFile(file)) {
        setFile(file)
      }
      return false // Prevent auto upload
    },
    onRemove: () => {
      setFile(null)
    },
    showUploadList: false,
  }

  const handleUpload = async () => {
    if (!file) {
      message.error('Please select a file first')
      return
    }

    try {
      const result = await uploadFile(file)
      message.success('File uploaded successfully! Analysis started.')
    } catch (error) {
      message.error(error.message || 'Upload failed')
    }
  }

  const getStatusDisplay = () => {
    if (!currentMeeting) return null

    const { status } = currentMeeting

    switch (status) {
      case 'pending':
        return (
          <div style={{ textAlign: 'center', padding: '48px 24px' }}>
            <LoadingOutlined style={{ fontSize: '48px', color: '#faad14', marginBottom: '24px' }} />
            <Title level={3}>Processing Started</Title>
            <Paragraph style={{ fontSize: '16px', color: '#8c8c8c' }}>
              Your file is in the queue for processing...
            </Paragraph>
          </div>
        )
      
      case 'processing':
        return (
          <div style={{ textAlign: 'center', padding: '48px 24px' }}>
            <LoadingOutlined style={{ fontSize: '48px', color: '#1890ff', marginBottom: '24px' }} />
            <Title level={3}>Analyzing Meeting</Title>
            <Paragraph style={{ fontSize: '16px', color: '#8c8c8c', marginBottom: '32px' }}>
              Transcribing audio and extracting insights...
            </Paragraph>
            <div style={{ maxWidth: '400px', margin: '0 auto' }}>
              <Progress percent={75} strokeColor="#1890ff" />
              <Text type="secondary" style={{ fontSize: '12px', marginTop: '8px', display: 'block' }}>
                This may take a few minutes
              </Text>
            </div>
          </div>
        )
      
      case 'completed':
        return (
          <div style={{ textAlign: 'center', padding: '48px 24px' }}>
            <CheckCircleOutlined style={{ fontSize: '48px', color: '#52c41a', marginBottom: '24px' }} />
            <Title level={3}>Analysis Complete!</Title>
            <Paragraph style={{ fontSize: '16px', color: '#8c8c8c', marginBottom: '32px' }}>
              Your meeting has been successfully analyzed.
            </Paragraph>
            <Button 
              type="primary"
              size="large"
              icon={<FileOutlined />}
              onClick={() => onSuccess(currentMeeting)}
            >
              View Results
            </Button>
          </div>
        )
      
      case 'failed':
        return (
          <div style={{ textAlign: 'center', padding: '48px 24px' }}>
            <ExclamationCircleOutlined style={{ fontSize: '48px', color: '#ff4d4f', marginBottom: '24px' }} />
            <Title level={3}>Analysis Failed</Title>
            <Paragraph style={{ fontSize: '16px', color: '#8c8c8c', marginBottom: '32px' }}>
              There was an error processing your file. Please try again.
            </Paragraph>
            <Button 
              type="primary"
              size="large"
              onClick={() => window.location.reload()}
            >
              Try Again
            </Button>
          </div>
        )
      
      default:
        return null
    }
  }

  // If we have a current meeting being processed, show status
  if (currentMeeting) {
    return (
      <div>
        <Space style={{ marginBottom: '24px' }}>
          <Button 
            icon={<ArrowLeftOutlined />}
            onClick={() => {
              if (onRefreshDashboard) onRefreshDashboard()
              onBack()
            }}
          >
            Back to Dashboard
          </Button>
        </Space>

        <Card>
          <div style={{ textAlign: 'center', marginBottom: '24px' }}>
            <Title level={4}>Processing Status</Title>
            <Text type="secondary">File: {currentMeeting.filename}</Text>
          </div>
          {getStatusDisplay()}
        </Card>
      </div>
    )
  }

  return (
    <div>
      {/* Header */}
      <Space style={{ marginBottom: '24px' }}>
        <Button 
          icon={<ArrowLeftOutlined />}
          onClick={() => {
            if (onRefreshDashboard) onRefreshDashboard()
            onBack()
          }}
        >
          Back to Dashboard
        </Button>
      </Space>

      {/* Hero Section */}
      <div style={{ textAlign: 'center', marginBottom: '32px' }}>
        <Title level={2}>Upload Your Meeting</Title>
        <Paragraph style={{ fontSize: '16px', color: '#8c8c8c', maxWidth: '600px', margin: '0 auto' }}>
          Transform your audio and video recordings into actionable insights with AI-powered analysis
        </Paragraph>
      </div>

      <Row gutter={24}>
        <Col xs={24} lg={16}>
          <Card title="Upload Meeting File" style={{ marginBottom: '24px' }}>
            {/* File Upload Area */}
            <Dragger {...uploadProps} style={{ marginBottom: '24px' }}>
              <p className="ant-upload-drag-icon">
                <InboxOutlined style={{ color: '#1890ff' }} />
              </p>
              <p className="ant-upload-text" style={{ fontSize: '18px', fontWeight: '500' }}>
                Click or drag file to this area to upload
              </p>
              <p className="ant-upload-hint" style={{ fontSize: '14px' }}>
                Support for audio and video files. Maximum file size: 100MB
              </p>
            </Dragger>

            {/* Selected File Display */}
            {file && (
              <Card size="small" style={{ backgroundColor: '#f6ffed', border: '1px solid #b7eb8f', marginBottom: '24px' }}>
                <Row align="middle" gutter={16}>
                  <Col>
                    <FileOutlined style={{ fontSize: '24px', color: '#52c41a' }} />
                  </Col>
                  <Col flex="auto">
                    <div>
                      <Text strong>{file.name}</Text>
                      <br />
                      <Text type="secondary">{(file.size / (1024 * 1024)).toFixed(2)} MB</Text>
                    </div>
                  </Col>
                  <Col>
                    <Space>
                      <Button 
                        type="primary"
                        icon={<UploadOutlined />}
                        onClick={handleUpload} 
                        loading={isUploading}
                        size="large"
                      >
                        {isUploading ? 'Uploading...' : 'Start Analysis'}
                      </Button>
                      <Button onClick={() => setFile(null)}>
                        Remove
                      </Button>
                    </Space>
                  </Col>
                </Row>
              </Card>
            )}

            {/* Upload Progress */}
            {isUploading && (
              <Card size="small" style={{ marginBottom: '24px' }}>
                <Space direction="vertical" style={{ width: '100%' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <Text>Uploading your file...</Text>
                    <Text>{uploadProgress}%</Text>
                  </div>
                  <Progress percent={uploadProgress} strokeColor="#1890ff" />
                </Space>
              </Card>
            )}

            {/* Error Display */}
            {error && (
              <Alert
                message="Upload Error"
                description={error}
                type="error"
                showIcon
                style={{ marginBottom: '24px' }}
              />
            )}
          </Card>
        </Col>

        <Col xs={24} lg={8}>
          <Card title="File Requirements" style={{ marginBottom: '24px' }}>
            <Space direction="vertical" style={{ width: '100%' }}>
              <div>
                <Text strong>Audio Formats</Text>
                <br />
                <Text type="secondary">MP3, WAV, AAC</Text>
              </div>
              
              <Divider style={{ margin: '12px 0' }} />
              
              <div>
                <Text strong>Video Formats</Text>
                <br />
                <Text type="secondary">MP4, AVI, MOV</Text>
              </div>
              
              <Divider style={{ margin: '12px 0' }} />
              
              <div>
                <Text strong>File Size Limit</Text>
                <br />
                <Text type="secondary">Maximum 100MB</Text>
              </div>
              
              <Divider style={{ margin: '12px 0' }} />
              
              <div>
                <Text strong>Processing Time</Text>
                <br />
                <Text type="secondary">Typically 1-5 minutes</Text>
              </div>
            </Space>
          </Card>

          <Card 
            title={
              <Space>
                <PlayCircleOutlined />
                <span>How it Works</span>
              </Space>
            }
          >
            <Space direction="vertical" style={{ width: '100%' }}>
              <div>
                <Text strong>1. Upload</Text>
                <br />
                <Text type="secondary">Select your meeting recording</Text>
              </div>
              
              <div>
                <Text strong>2. Process</Text>
                <br />
                <Text type="secondary">AI transcribes and analyzes content</Text>
              </div>
              
              <div>
                <Text strong>3. Insights</Text>
                <br />
                <Text type="secondary">Get summaries, action items, and key points</Text>
              </div>
            </Space>
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default FileUpload