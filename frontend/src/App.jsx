import { useEffect } from 'react'
import { ConfigProvider, App as AntApp } from 'antd'
import { BrowserRouter as Router } from 'react-router-dom'
import useAuthStore from '@/stores/authStore'
import AuthForm from '@/components/AuthForm'
import MainLayout from '@/components/MainLayout'
import './App.css'

// Ant Design theme configuration
const theme = {
  token: {
    colorPrimary: '#1890ff',
    colorSuccess: '#52c41a',
    colorWarning: '#faad14',
    colorError: '#ff4d4f',
    colorInfo: '#1890ff',
    borderRadius: 8,
    wireframe: false,
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
  },
  components: {
    Layout: {
      bodyBg: '#f5f5f5',
      siderBg: '#ffffff',
      headerBg: '#ffffff',
    },
    Card: {
      borderRadiusLG: 12,
      paddingLG: 24,
    },
    Button: {
      borderRadius: 8,
      fontWeight: 500,
    },
    Menu: {
      itemBorderRadius: 8,
      subMenuItemBorderRadius: 6,
    },
  },
}

function App() {
  const { isAuthenticated, token, fetchUserInfo } = useAuthStore()

  useEffect(() => {
    // If we have a token but no user info, fetch it
    if (token && isAuthenticated) {
      fetchUserInfo()
    }
  }, [token, isAuthenticated, fetchUserInfo])

  return (
    <ConfigProvider theme={theme}>
      <AntApp>
        <Router>
          <div className="app-layout">
            {isAuthenticated ? <MainLayout /> : <AuthForm />}
          </div>
        </Router>
      </AntApp>
    </ConfigProvider>
  )
}

export default App