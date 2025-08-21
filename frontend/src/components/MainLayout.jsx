import { useState, useEffect } from 'react'
import { Layout, Menu, Avatar, Dropdown, Typography, Space, Badge } from 'antd'
import { 
  DashboardOutlined,
  FileTextOutlined,
  UploadOutlined,
  HistoryOutlined,
  SettingOutlined,
  UserOutlined,
  LogoutOutlined,
  BellOutlined
} from '@ant-design/icons'
import useAuthStore from '@/stores/authStore'
import useMeetingStore from '@/stores/meetingStore'
import Dashboard from './Dashboard'
import FileUpload from './FileUpload'
import MeetingResults from './MeetingResults'

const { Header, Sider, Content } = Layout
const { Title, Text } = Typography

const MainLayout = () => {
  const [collapsed, setCollapsed] = useState(false)
  const [selectedKey, setSelectedKey] = useState('dashboard')
  const [selectedMeeting, setSelectedMeeting] = useState(null)
  
  const { user, logout } = useAuthStore()
  const { meetings, fetchMeetings } = useMeetingStore()

  useEffect(() => {
    fetchMeetings()
  }, [fetchMeetings])

  const handleLogout = () => {
    logout()
  }

  const userMenuItems = [
    {
      key: 'profile',
      icon: <UserOutlined />,
      label: 'Profile',
    },
    {
      key: 'settings',
      icon: <SettingOutlined />,
      label: 'Settings',
    },
    {
      type: 'divider',
    },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: 'Logout',
      onClick: handleLogout,
    },
  ]

  const sidebarMenuItems = [
    {
      key: 'dashboard',
      icon: <DashboardOutlined />,
      label: 'Dashboard',
    },
    {
      key: 'upload',
      icon: <UploadOutlined />,
      label: 'Upload Meeting',
    },
    {
      key: 'meetings',
      icon: <FileTextOutlined />,
      label: 'Your Meetings',
    },
    {
      key: 'history',
      icon: <HistoryOutlined />,
      label: 'History',
    },
  ]

  const processingCount = meetings.filter(m => m.status === 'processing' || m.status === 'pending').length

  const renderContent = () => {
    if (selectedMeeting) {
      return (
        <MeetingResults 
          meeting={selectedMeeting} 
          onBack={() => setSelectedMeeting(null)} 
        />
      )
    }

    switch (selectedKey) {
      case 'dashboard':
        return <Dashboard onViewMeeting={setSelectedMeeting} />
      case 'upload':
        return (
          <FileUpload 
            onBack={() => setSelectedKey('dashboard')}
            onSuccess={(meeting) => {
              setSelectedKey('dashboard')
              setSelectedMeeting(meeting)
            }}
            onRefreshDashboard={() => fetchMeetings()}
          />
        )
      case 'meetings':
        return <Dashboard onViewMeeting={setSelectedMeeting} showOnlyMeetings />
      case 'history':
        return <Dashboard onViewMeeting={setSelectedMeeting} showHistory />
      default:
        return <Dashboard onViewMeeting={setSelectedMeeting} />
    }
  }

  return (
    <Layout className="main-layout">
      <Sider 
        trigger={null} 
        collapsible 
        collapsed={collapsed}
        width={260}
        style={{
          background: '#ffffff',
          borderRight: '1px solid #f0f0f0',
          boxShadow: '2px 0 8px rgba(0, 0, 0, 0.06)',
        }}
      >
        <div style={{ 
          padding: collapsed ? '16px 8px' : '24px 24px 16px 24px',
          borderBottom: '1px solid #f0f0f0',
          marginBottom: '8px'
        }}>
          <Space align="center" size={12}>
            <div style={{
              width: 32,
              height: 32,
              background: 'linear-gradient(135deg, #1890ff, #36cfc9)',
              borderRadius: 8,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'white',
              fontSize: '16px',
              fontWeight: 'bold'
            }}>
              AI
            </div>
            {!collapsed && (
              <div>
                <Title level={5} style={{ margin: 0, color: '#1890ff' }}>
                  AI Meetings
                </Title>
                <Text type="secondary" style={{ fontSize: '12px' }}>
                  Intelligence Platform
                </Text>
              </div>
            )}
          </Space>
        </div>

        <Menu
          mode="inline"
          selectedKeys={[selectedKey]}
          items={sidebarMenuItems}
          onClick={({ key }) => {
            setSelectedKey(key)
            setSelectedMeeting(null)
          }}
          style={{
            border: 'none',
            background: 'transparent',
            padding: '0 12px'
          }}
        />
      </Sider>

      <Layout>
        <Header style={{
          background: '#ffffff',
          padding: '0 24px',
          borderBottom: '1px solid #f0f0f0',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          boxShadow: '0 2px 8px rgba(0, 0, 0, 0.06)',
        }}>
          <Space align="center">
            <Title level={4} style={{ margin: 0, color: '#262626' }}>
              {selectedKey === 'dashboard' && 'Dashboard'}
              {selectedKey === 'upload' && 'Upload Meeting'}
              {selectedKey === 'meetings' && 'Your Meetings'}
              {selectedKey === 'history' && 'History'}
              {selectedMeeting && 'Meeting Results'}
            </Title>
          </Space>

          <Space align="center" size={16}>
            <Badge count={processingCount} size="small">
              <BellOutlined style={{ fontSize: '18px', color: '#8c8c8c' }} />
            </Badge>
            
            <Dropdown
              menu={{ items: userMenuItems }}
              placement="bottomRight"
              trigger={['click']}
            >
              <Space style={{ cursor: 'pointer' }}>
                <Avatar 
                  style={{ backgroundColor: '#1890ff' }} 
                  icon={<UserOutlined />} 
                  size="default"
                />
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-start' }}>
                  <Text strong style={{ fontSize: '14px' }}>
                    {user?.email?.split('@')[0] || 'User'}
                  </Text>
                  <Text type="secondary" style={{ fontSize: '12px', lineHeight: 1 }}>
                    {user?.email}
                  </Text>
                </div>
              </Space>
            </Dropdown>
          </Space>
        </Header>

        <Content style={{
          margin: '24px',
          padding: 0,
          background: 'transparent',
          overflow: 'auto',
        }}>
          {renderContent()}
        </Content>
      </Layout>
    </Layout>
  )
}

export default MainLayout
