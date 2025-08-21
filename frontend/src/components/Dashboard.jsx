import { useEffect, useState, useCallback } from 'react'
import { 
  Card, 
  Row, 
  Col, 
  Statistic, 
  Button, 
  Table, 
  Tag, 
  Space, 
  Typography, 
  Empty, 
  Spin,
  Popconfirm,
  message,
  Avatar
} from 'antd'
import { 
  FileTextOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  UploadOutlined,
  EyeOutlined,
  DeleteOutlined,
  CalendarOutlined,
  TrophyOutlined,
  RiseOutlined
} from '@ant-design/icons'
import dayjs from 'dayjs'
import relativeTime from 'dayjs/plugin/relativeTime'
import useMeetingStore from '@/stores/meetingStore'

dayjs.extend(relativeTime)

const { Title, Paragraph, Text } = Typography

const Dashboard = ({ onViewMeeting, showOnlyMeetings = false, showHistory = false }) => {
  const [loading, setLoading] = useState(false)
  
  const { 
    meetings, 
    isLoading, 
    fetchMeetings, 
    fetchMeetingResults,
    deleteMeeting,
  } = useMeetingStore()

  // Refresh function to fetch latest data
  const refreshDashboard = useCallback(async () => {
    setLoading(true)
    try {
      await fetchMeetings()
    } finally {
      setLoading(false)
    }
  }, [fetchMeetings])

  useEffect(() => {
    refreshDashboard()
  }, [refreshDashboard])

  // Auto-refresh every 30 seconds
  useEffect(() => {
    const interval = setInterval(() => {
      refreshDashboard()
    }, 30000)

    return () => clearInterval(interval)
  }, [refreshDashboard])

  const handleViewMeeting = async (meeting) => {
    try {
      setLoading(true)
      const latestMeeting = await fetchMeetingResults(meeting.id)
      onViewMeeting(latestMeeting)
    } catch (error) {
      onViewMeeting(meeting)
      message.error('Could not fetch latest results, showing cached data')
    } finally {
      setLoading(false)
    }
  }

  const handleDeleteMeeting = async (meetingId, meetingName) => {
    try {
      setLoading(true)
      await deleteMeeting(meetingId)
      message.success('Meeting deleted successfully')
    } catch (error) {
      message.error('Failed to delete meeting')
    } finally {
      setLoading(false)
    }
  }

  const getStatusTag = (status) => {
    const statusConfig = {
      completed: { color: 'success', icon: <CheckCircleOutlined />, text: 'Completed' },
      processing: { color: 'processing', icon: <ClockCircleOutlined />, text: 'Processing' },
      pending: { color: 'warning', icon: <ClockCircleOutlined />, text: 'Pending' },
      failed: { color: 'error', icon: <ClockCircleOutlined />, text: 'Failed' },
    }
    
    const config = statusConfig[status] || statusConfig.pending
    return (
      <Tag color={config.color} icon={config.icon}>
        {config.text}
      </Tag>
    )
  }

  const columns = [
    {
      title: 'Meeting',
      dataIndex: 'filename',
      key: 'filename',
      render: (filename) => (
        <Space>
          <Avatar 
            style={{ backgroundColor: '#f56a00' }} 
            icon={<FileTextOutlined />} 
            size="small"
          />
          <Text strong>{filename}</Text>
        </Space>
      ),
    },
    {
      title: 'Date',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (date) => (
        <Space>
          <CalendarOutlined style={{ color: '#8c8c8c' }} />
          <Text type="secondary">{dayjs(date).format('MMM D, YYYY')}</Text>
        </Space>
      ),
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      render: (status) => getStatusTag(status),
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_, record) => (
        <Space>
          {record.status === 'completed' && (
            <Button
              type="primary"
              size="small"
              icon={<EyeOutlined />}
              onClick={() => handleViewMeeting(record)}
            >
              View Results
            </Button>
          )}
          <Popconfirm
            title="Delete Meeting"
            description={`Are you sure you want to delete "${record.filename}"?`}
            onConfirm={() => handleDeleteMeeting(record.id, record.filename)}
            okText="Yes"
            cancelText="No"
          >
            <Button
              danger
              size="small"
              icon={<DeleteOutlined />}
            >
              Delete
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  const completedMeetings = meetings.filter(m => m.status === 'completed').length
  const processingMeetings = meetings.filter(m => m.status === 'processing' || m.status === 'pending').length
  const totalMeetings = meetings.length

  if (showOnlyMeetings) {
    return (
      <div>
        <Card>
          <Table
            columns={columns}
            dataSource={meetings}
            rowKey="id"
            loading={isLoading || loading}
            pagination={{
              pageSize: 10,
              showSizeChanger: true,
              showQuickJumper: true,
              showTotal: (total, range) => `${range[0]}-${range[1]} of ${total} meetings`,
            }}
            locale={{
              emptyText: (
                <Empty
                  description="No meetings found"
                  image={Empty.PRESENTED_IMAGE_SIMPLE}
                />
              ),
            }}
          />
        </Card>
      </div>
    )
  }

  if (showHistory) {
    return (
      <div>
        <Card>
          <Title level={4}>Meeting History</Title>
          <Paragraph type="secondary">
            View all your past meetings and their analysis results
          </Paragraph>
          <Table
            columns={columns}
            dataSource={meetings.filter(m => m.status === 'completed')}
            rowKey="id"
            loading={isLoading || loading}
            pagination={{
              pageSize: 10,
              showSizeChanger: true,
              showQuickJumper: true,
              showTotal: (total, range) => `${range[0]}-${range[1]} of ${total} completed meetings`,
            }}
            locale={{
              emptyText: (
                <Empty
                  description="No completed meetings found"
                  image={Empty.PRESENTED_IMAGE_SIMPLE}
                />
              ),
            }}
          />
        </Card>
      </div>
    )
  }

  return (
    <div style={{ padding: '0' }}>
      {/* Statistics Cards */}
      <Row gutter={[24, 24]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={8}>
          <Card className="hover-card">
            <Statistic
              title="Total Meetings"
              value={totalMeetings}
              prefix={<FileTextOutlined style={{ color: '#1890ff' }} />}
              valueStyle={{ color: '#1890ff' }}
            />
            <Text type="secondary" style={{ fontSize: '12px' }}>
              All your meetings
            </Text>
          </Card>
        </Col>
        <Col xs={24} sm={8}>
          <Card className="hover-card">
            <Statistic
              title="Completed"
              value={completedMeetings}
              prefix={<CheckCircleOutlined style={{ color: '#52c41a' }} />}
              valueStyle={{ color: '#52c41a' }}
            />
            <Text type="secondary" style={{ fontSize: '12px' }}>
              Ready to view
            </Text>
          </Card>
        </Col>
        <Col xs={24} sm={8}>
          <Card className="hover-card">
            <Statistic
              title="Processing"
              value={processingMeetings}
              prefix={<ClockCircleOutlined style={{ color: '#faad14' }} />}
              valueStyle={{ color: '#faad14' }}
            />
            <Text type="secondary" style={{ fontSize: '12px' }}>
              In progress
            </Text>
          </Card>
        </Col>
      </Row>

      {/* Welcome Section */}
      <Card style={{ marginBottom: 24, background: 'linear-gradient(135deg, #e6f7ff 0%, #f0f9ff 100%)', border: '1px solid #91d5ff' }}>
        <Row align="middle" gutter={24}>
          <Col flex="auto">
            <Space direction="vertical" size={8}>
              <Title level={3} style={{ margin: 0, color: '#1890ff' }}>
                Welcome to AI Meeting Intelligence
              </Title>
              <Paragraph style={{ margin: 0, fontSize: '16px', color: '#595959' }}>
                Upload, analyze, and extract meaningful insights from your meetings with AI-powered intelligence
              </Paragraph>
            </Space>
          </Col>
          <Col>
            <Button 
              type="primary" 
              size="large" 
              icon={<UploadOutlined />}
              style={{ height: '48px', fontSize: '16px' }}
              onClick={() => {
                // This should be handled by the parent MainLayout
                console.log('Upload button clicked - should navigate to upload')
              }}
            >
              Analyze New Meeting
            </Button>
          </Col>
        </Row>
      </Card>

      {/* Recent Meetings */}
      <Card 
        title={
          <Space>
            <TrophyOutlined style={{ color: '#faad14' }} />
            <span>Recent Meetings</span>
          </Space>
        }
        extra={
          <Button 
            type="text" 
            onClick={refreshDashboard}
            loading={loading}
            icon={<RiseOutlined />}
          >
            Refresh
          </Button>
        }
      >
        {isLoading || loading ? (
          <div style={{ textAlign: 'center', padding: '40px 0' }}>
            <Spin size="large" />
          </div>
        ) : meetings.length === 0 ? (
          <Empty
            description={
              <div>
                <Title level={4} type="secondary">No meetings yet</Title>
                <Paragraph type="secondary">
                  Upload your first meeting to get started with AI insights
                </Paragraph>
                <Button 
                  type="primary" 
                  icon={<UploadOutlined />}
                  onClick={() => {
                    // This should be handled by the parent MainLayout
                    console.log('Upload button clicked - should navigate to upload')
                  }}
                >
                  Upload Your First Meeting
                </Button>
              </div>
            }
            image={Empty.PRESENTED_IMAGE_SIMPLE}
          />
        ) : (
          <Table
            columns={columns}
            dataSource={meetings.slice(0, 5)}
            rowKey="id"
            pagination={false}
            size="middle"
            showHeader={false}
          />
        )}
      </Card>
    </div>
  )
}

export default Dashboard