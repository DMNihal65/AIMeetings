import { useState } from 'react'
import { 
  Card, 
  Form, 
  Input, 
  Button, 
  Typography, 
  Space, 
  Row, 
  Col, 
  Divider,
  message 
} from 'antd'
import { 
  UserOutlined, 
  LockOutlined, 
  MailOutlined,
  EyeInvisibleOutlined,
  EyeTwoTone
} from '@ant-design/icons'
import useAuthStore from '@/stores/authStore'

const { Title, Paragraph, Text } = Typography

const AuthForm = () => {
  const [isLogin, setIsLogin] = useState(true)
  const [loading, setLoading] = useState(false)
  const [form] = Form.useForm()
  
  const { login, register } = useAuthStore()

  const handleSubmit = async (values) => {
    setLoading(true)
    try {
      if (isLogin) {
        await login(values.email, values.password)
        message.success('Welcome back! Login successful.')
      } else {
        await register(values.email, values.password)
        message.success('Account created successfully! You are now logged in.')
      }
    } catch (error) {
      message.error(error.message || 'An error occurred. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const toggleMode = () => {
    setIsLogin(!isLogin)
    form.resetFields()
  }

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      padding: '20px'
    }}>
      <Row justify="center" style={{ width: '100%', maxWidth: '1200px' }}>
        <Col xs={24} sm={20} md={16} lg={12} xl={10}>
          <Card
            style={{
              borderRadius: '16px',
              boxShadow: '0 20px 40px rgba(0, 0, 0, 0.1)',
              border: 'none',
              overflow: 'hidden'
            }}
          >
            {/* Header Section */}
            <div style={{ 
              textAlign: 'center', 
              marginBottom: '32px',
              padding: '8px 0'
            }}>
              <div style={{
                width: '64px',
                height: '64px',
                background: 'linear-gradient(135deg, #1890ff, #36cfc9)',
                borderRadius: '16px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                margin: '0 auto 16px',
                color: 'white',
                fontSize: '24px',
                fontWeight: 'bold',
                boxShadow: '0 8px 16px rgba(24, 144, 255, 0.3)'
              }}>
                AI
              </div>
              
              <Title level={2} style={{ margin: '0 0 8px 0', color: '#262626' }}>
                {isLogin ? 'Welcome Back' : 'Create Account'}
              </Title>
              
              <Paragraph style={{ 
                margin: 0, 
                color: '#8c8c8c',
                fontSize: '16px'
              }}>
                {isLogin 
                  ? 'Sign in to access your AI Meeting Intelligence dashboard'
                  : 'Join us to start analyzing your meetings with AI'
                }
              </Paragraph>
            </div>

            {/* Form Section */}
            <Form
              form={form}
              name="auth-form"
              onFinish={handleSubmit}
              layout="vertical"
              size="large"
              requiredMark={false}
            >
              <Form.Item
                name="email"
                label="Email Address"
                rules={[
                  { required: true, message: 'Please enter your email' },
                  { type: 'email', message: 'Please enter a valid email address' }
                ]}
              >
                <Input
                  prefix={<MailOutlined style={{ color: '#bfbfbf' }} />}
                  placeholder="Enter your email"
                  style={{ 
                    borderRadius: '8px',
                    height: '48px'
                  }}
                />
              </Form.Item>

              <Form.Item
                name="password"
                label="Password"
                rules={[
                  { required: true, message: 'Please enter your password' },
                  { min: 6, message: 'Password must be at least 6 characters' }
                ]}
              >
                <Input.Password
                  prefix={<LockOutlined style={{ color: '#bfbfbf' }} />}
                  placeholder="Enter your password"
                  iconRender={(visible) => (visible ? <EyeTwoTone /> : <EyeInvisibleOutlined />)}
                  style={{ 
                    borderRadius: '8px',
                    height: '48px'
                  }}
                />
              </Form.Item>

              {!isLogin && (
                <Form.Item
                  name="confirmPassword"
                  label="Confirm Password"
                  dependencies={['password']}
                  rules={[
                    { required: true, message: 'Please confirm your password' },
                    ({ getFieldValue }) => ({
                      validator(_, value) {
                        if (!value || getFieldValue('password') === value) {
                          return Promise.resolve()
                        }
                        return Promise.reject(new Error('Passwords do not match'))
                      },
                    }),
                  ]}
                >
                  <Input.Password
                    prefix={<LockOutlined style={{ color: '#bfbfbf' }} />}
                    placeholder="Confirm your password"
                    iconRender={(visible) => (visible ? <EyeTwoTone /> : <EyeInvisibleOutlined />)}
                    style={{ 
                      borderRadius: '8px',
                      height: '48px'
                    }}
                  />
                </Form.Item>
              )}

              <Form.Item style={{ marginBottom: '16px' }}>
                <Button
                  type="primary"
                  htmlType="submit"
                  loading={loading}
                  block
                  style={{ 
                    height: '48px',
                    borderRadius: '8px',
                    fontSize: '16px',
                    fontWeight: '500',
                    background: 'linear-gradient(135deg, #1890ff, #36cfc9)',
                    border: 'none',
                    boxShadow: '0 4px 12px rgba(24, 144, 255, 0.3)'
                  }}
                >
                  {isLogin ? 'Sign In' : 'Create Account'}
                </Button>
              </Form.Item>
            </Form>

            <Divider style={{ margin: '24px 0' }}>
              <Text type="secondary">or</Text>
            </Divider>

            {/* Toggle Section */}
            <div style={{ textAlign: 'center' }}>
              <Text type="secondary">
                {isLogin ? "Don't have an account? " : "Already have an account? "}
              </Text>
              <Button 
                type="link" 
                onClick={toggleMode}
                style={{ 
                  padding: 0, 
                  fontSize: '14px',
                  fontWeight: '500'
                }}
              >
                {isLogin ? 'Sign Up' : 'Sign In'}
              </Button>
            </div>

            {/* Footer */}
            <div style={{ 
              textAlign: 'center', 
              marginTop: '32px',
              padding: '16px 0',
              borderTop: '1px solid #f0f0f0'
            }}>
              <Text type="secondary" style={{ fontSize: '12px' }}>
                By continuing, you agree to our Terms of Service and Privacy Policy
              </Text>
            </div>
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default AuthForm