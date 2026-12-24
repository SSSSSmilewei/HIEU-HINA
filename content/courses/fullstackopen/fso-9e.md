> 来源：Full Stack Open 官方英文教材（© University of Helsinki，CC BY-NC-SA 3.0）。中文为海纳协会机器辅助翻译的非官方译文，仅抽查校对，按同一协议共享，仅供非商业学习；版权归原作者所有。

### 在现有代码库上工作

第一次接触一个现有代码库时，最好先对项目的约定和结构有个整体了解。可以从阅读仓库根目录的 *README.md* 开始研究。README 通常包含应用的简要说明、使用它的要求，以及怎样启动开发环境。如果没有 README，或者有人为了「节省时间」只留了个空壳，可以看一眼 *package.json*。启动应用、到处点一点，确认开发环境能正常工作，总是个好主意。

也可以浏览目录结构，了解应用的功能和所用的架构。这些并不总是一目了然，开发者可能选择了你不熟悉的代码组织方式。本部分余下内容使用的[示例项目](https://github.com/fullstack-hy2020/patientor)是按功能组织的。你可以看到应用有哪些页面，以及一些通用组件，例如模态框和状态。要记住，各项功能的范围可能不同。比如模态框是界面层面的可见组件，而状态则相当于业务逻辑，在幕后组织数据供应用其他部分使用。

TypeScript 通过类型告诉你会遇到什么样的数据结构、函数、组件和状态。可以从查找 *types.ts* 之类的文件入手。VSCode 帮助很大，只要把变量和参数高亮，就能得到不少信息。当然，这一切取决于项目中类型的使用方式。

如果项目有单元测试、集成测试或端到端测试，阅读它们多半很有益。重构或给应用添加新功能时，测试用例是最重要的工具。在代码里敲敲打打时，你需要确保不破坏任何现有功能。修改代码时，TypeScript 还能在参数和返回类型方面给你指引。

要记住，读代码本身就是一种技能，第一遍读不懂不必担心。代码里可能有很多边界情况，开发周期中可能这里那里陆续加了些逻辑。很难想象之前的开发者是在和什么样的问题搏斗。可以把它们想象成[树木的年轮](https://en.wikipedia.org/wiki/Dendrochronology#Growth_rings)。要全部理解，需要深入钻研代码和业务领域的需求。读的代码越多，理解代码的能力就越强。你这一生读的代码很可能远远多于自己写的代码。

### Patientor 前端

该动手为我们在[练习 9.8-9.13](https://fullstackopen.com/en/part9/typing_an_express_app) 中构建的后端完成前端了。实际上，要完成整个应用，还需要给后端添加一些新功能。

在深入代码之前，先把前端和后端都启动起来。

如果一切顺利，应该会看到一个患者列表页面。它从后端获取患者列表，以简单表格的形式渲染到屏幕上。页面上还有一个在后端创建新患者的按钮。由于我们用的是模拟数据而不是数据库，数据不会持久保存，关掉后端就会删除我们添加的所有数据。界面设计不是创作者们的强项，所以暂时不管界面了。

确认一切正常之后，就可以开始研究代码了。有意思的东西都在 *src* 文件夹里。为了方便你，应用里已经有一个 *types.ts* 文件存放基础类型，你需要在练习中扩展或重构它。

原则上，前端和后端可以使用同样的类型，但通常前端对数据有不同的数据结构和使用场景，导致类型有所不同。
比如前端有状态，可能想用对象或 Map 存数据，而后端用的是数组。前端也未必需要后端保存的数据对象的全部字段，还可能需要增加一些用于渲染的新字段。

目录结构如下：

![vscode 中 patientor 的目录结构](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/34brandnew.png)

除了组件 *App* 和一个 services 目录，目前主要有三个组件：*AddPatientModal* 和 *PatientListPage* 各自定义在一个目录中，组件 *HealthRatingBar* 定义在一个文件中。如果某个组件有一些应用其他地方用不到的子组件，把这个组件和它的子组件放在一个目录里可能是个好主意。比如现在 AddPatientModal 定义在文件 *components/AddPatientModal/index.tsx* 中，它的子组件 *AddPatientForm* 在同一目录下的单独文件里。

代码里没有什么太出人意料的地方。状态以及与后端的通信用 *useState* hook 和 Axios 实现，和上一节的笔记应用类似。应用样式使用 [Material UI](https://fullstackopen.com/en/part7/more_about_styles#material-ui)，导航结构使用 [React Router](https://fullstackopen.com/en/part7/react_router) 实现，这两者我们在课程第 7 部分都已经熟悉了。

从类型标注的角度看，有几处有意思的地方。组件 *App* 把函数 *setPatients* 作为 prop 传给组件 *PatientListPage*：

```js
const App = () => {
  const [patients, setPatients] = useState<Patient[]>([]); // highlight-line

  // ...
  
  return (
    <div className="App">
      <Router>
        <Container>
          <Routes>
            // ...
            <Route path="/" element={
              <PatientListPage
                patients={patients}
                setPatients={setPatients} // highlight-line
              />} 
            />
          </Routes>
        </Container>
      </Router>
    </div>
  );
};
```

为了让 TypeScript 编译器满意，props 这样标注类型：

```js
interface Props {
  patients : Patient[]
  setPatients: React.Dispatch<React.SetStateAction<Patient[]>>
}

const PatientListPage = ({ patients, setPatients } : Props ) => { 
  // ...
}
```

所以函数 *setPatients* 的类型是 *React.Dispatch<React.SetStateAction<Patient[]>>*。把鼠标悬停在函数上，可以在编辑器里看到这个类型：

![vscode 显示 setPatients 的类型为 Patient 数组](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/73new.png)

[React TypeScript cheatsheet](https://react-typescript-cheatsheet.netlify.app/docs/basic/getting-started/basic_type_example#basic-prop-types-examples) 有一份很不错的常见 prop 类型列表，当 props 的合适类型不那么明显时，可以到那里寻求帮助。

*PatientListPage* 给组件 *AddPatientModal* 传了四个 prop，其中两个是函数。来看看它们是怎么标注类型的：

```js
const PatientListPage = ({ patients, setPatients } : Props ) => {

  const [modalOpen, setModalOpen] = useState<boolean>(false);
  const [error, setError] = useState<string>();

  // ...

  const closeModal = (): void => { // highlight-line
    setModalOpen(false);
    setError(undefined);
  };

  const submitNewPatient = async (values: PatientFormValues) => { // highlight-line
    // ...
  };
  // ...

  return (
    <div className="App">
      // ...
      <AddPatientModal
        modalOpen={modalOpen}
        onSubmit={submitNewPatient} // highlight-line
        error={error}
        onClose={closeModal} // highlight-line
      />
    </div>
  );
};
```

类型如下：

```js
interface Props {
  modalOpen: boolean;
  onClose: () => void;
  onSubmit: (values: PatientFormValues) => void;
  error?: string;
}

const AddPatientModal = ({ modalOpen, onClose, onSubmit, error }: Props) => {
  // ...
}
```

*onClose* 只是一个不接收参数、也不返回任何东西的函数，所以类型是：

```js
() => void
```

*onSubmit* 的类型更有意思一些，它有一个 *PatientFormValues* 类型的参数。函数的返回值是 _&#60;void&#62;_。同样，函数类型用箭头语法书写：

```js
(values: PatientFormValues) => <void>
```

*async* 函数的返回值是一个 [promise](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/async_function#return_value)，其中的值就是函数返回的值。我们的函数什么都不返回，所以正确的返回类型就是 _&#60;void&#62;_。

<div class="tasks">

### 练习 9.21-9.22

我们很快会给应用添加一个新类型 *Entry*，它表示一条简单的患者病历记录。它包括记录文字（即 *description*）、创建日期、创建记录的专科医生信息，以及可能有的诊断代码。诊断代码对应 */api/diagnoses* 接口地址返回的 ICD-10 代码。我们的简单实现是：每个患者有一个记录数组。

在开始之前，需要做一些准备工作。

#### 9.21: Patientor，第 1 步

在后端创建接口地址 */api/patients/:id*，返回某一位患者的全部信息，包括患者记录数组（目前所有患者的这个数组都是空的）。暂时按下面的方式扩展后端类型：

```js
// eslint-disable-next-line @typescript-eslint/no-empty-object-type
export interface Entry {
}

export interface Patient {
  id: string;
  name: string;
  ssn: string;
  occupation: string;
  gender: Gender;
  dateOfBirth: string;
  entries: Entry[] // highlight-line
}

export type NonSensitivePatient = Omit<Patient, 'ssn' | 'entries'>;  // highlight-line
```

响应应该是这样的：

![浏览器访问患者时显示空的 entries 数组](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/38a.png)

#### 9.22: Patientor，第 2 步

在前端创建一个显示患者完整信息的页面。

用户应该能够点击患者姓名查看该患者的信息。

从上一个练习创建的接口地址获取数据。

新组件可以使用 [MaterialUI](https://material-ui.com/)，但这由你决定，因为我们现在的重点是 TypeScript。

如果还没掌握 [React Router](https://reactrouter.com/en/main/start/tutorial) 的工作方式，可以看看[第 7 部分](https://fullstackopen.com/en/part7/react_router)。

结果可以是这样的：

![浏览器显示 patientor 中的一位患者](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/39x.png)

示例使用 [Material UI Icons](https://mui.com/components/material-icons/) 来表示性别。

</div>

### 完整的病历记录

在[练习 9.10](https://fullstackopen.com/en/part9/typing_an_express_app#exercises-9-10-9-11) 中我们实现了一个获取各种诊断信息的接口地址，但到现在还完全没用过它。
既然现在有了查看患者信息的页面，不妨把数据扩充一下。
我们给患者数据添加一个 *Entry* 字段，让患者数据包含他们的病历记录，包括可能的诊断。

丢掉后端原来的患者初始数据，改用[这份扩展格式的数据](https://github.com/fullstack-hy2020/misc/blob/master/patients-full.ts)。

现在根据手头的数据创建一个合适的 *Entry* 类型。

仔细看一下数据，会发现各条记录彼此差别很大。比如看看前两条记录：

```js
{
  id: 'd811e46d-70b3-4d90-b090-4535c7cf8fb1',
  date: '2015-01-02',
  type: 'Hospital',
  specialist: 'MD House',
  diagnosisCodes: ['S62.5'],
  description:
    "Healing time appr. 2 weeks. patient doesn't remember how he got the injury.",
  discharge: {
    date: '2015-01-16',
    criteria: 'Thumb has healed.',
  }
}
...
{
  id: 'fcd59fa6-c4b4-4fec-ac4d-df4fe1f85f62',
  date: '2019-08-05',
  type: 'OccupationalHealthcare',
  specialist: 'MD House',
  employerName: 'HyPD',
  diagnosisCodes: ['Z57.1', 'Z74.3', 'M51.2'],
  description:
    'Patient mistakenly found himself in a nuclear plant waste site without protection gear. Very minor radiation poisoning. ',
  sickLeave: {
    startDate: '2019-08-05',
    endDate: '2019-08-28'
  }
}
```

马上可以看出，虽然前几个字段相同，但第一条记录有 *discharge* 字段，第二条有 *employerName* 和 *sickLeave* 字段。所有记录似乎都有一些共同字段，但有些字段是特定记录独有的。

看 *type* 字段可以发现，记录有三种：

- *OccupationalHealthcare*
- *Hospital*
- *HealthCheck*

这说明我们需要三个独立的类型。由于它们有一些共同字段，可以创建一个基础记录接口，再用各类型独有的字段扩展它。

从数据来看，*id*、*description*、*date* 和 *specialist* 这些字段在每条记录里都有。此外，*diagnosisCodes* 似乎只出现在一条 *OccupationalHealthcare* 记录和一条 *Hospital* 记录里。即使在这两类记录中它也不是总被使用，所以可以放心地认为这个字段是可选的。也可以考虑把它加到 *HealthCheck* 类型上，因为它可能只是在这几条特定记录里没用到。

于是，可供各类型扩展的 *BaseEntry* 如下：

```js
interface BaseEntry {
  id: string;
  description: string;
  date: string;
  specialist: string;
  diagnosisCodes?: string[];
}
```

如果想再精细一点，既然后端已经定义了 *Diagnosis* 类型，可以直接引用 *Diagnosis* 类型的 *code* 字段，以防它的类型将来改变。可以这样做：

```js
interface BaseEntry {
  id: string;
  description: string;
  date: string;
  specialist: string;
  diagnosisCodes?: Diagnosis['code'][];
}
```

正如[本部分前面](https://fullstackopen.com/en/part9/first_steps_with_type_script/#the-alternative-array-syntax)提到的，可以用 _Array&#60;Type&#62;_ 语法定义数组，而不写成 *Type[]*。在这个特定场合，写 *Diagnosis['code'][]* 看起来有点怪，所以我们决定用另一种语法（ESlint 规则 [array-simple](https://typescript-eslint.io/rules/array-type/#array-simple) 也推荐这样写）：

```js
interface BaseEntry {
  id: string;
  description: string;
  date: string;
  specialist: string;
  diagnosisCodes?: Array<Diagnosis['code']>; // highlight-line
}
```

定义好 *BaseEntry* 之后，就可以开始创建实际使用的扩展记录类型了。先创建 *HealthCheckEntry* 类型。

*HealthCheck* 类型的记录包含字段 *HealthCheckRating*，它是 0 到 3 的整数，0 表示 *Healthy*（健康），3 表示 *CriticalRisk*（危急）。这正是定义枚举的绝佳场景。
按照这些规格，可以这样编写 *HealthCheckEntry* 类型定义：

```js
export enum HealthCheckRating {
  "Healthy" = 0,
  "LowRisk" = 1,
  "HighRisk" = 2,
  "CriticalRisk" = 3
}

interface HealthCheckEntry extends BaseEntry {
  type: "HealthCheck";
  healthCheckRating: HealthCheckRating;
}
```

现在只需再创建 *OccupationalHealthcareEntry* 和 *HospitalEntry* 类型，就能把它们组成联合类型，作为 Entry 类型导出：

```js
export type Entry =
  | HospitalEntry
  | OccupationalHealthcareEntry
  | HealthCheckEntry;
```

### 对联合类型使用 Omit

关于联合类型有一个要点：用 *Omit* 从中排除属性时，它的行为可能出乎意料。假设想从每个 *Entry* 中去掉 *id*。我们可能会想到这样写：

```js
Omit<Entry, 'id'>
```

但[结果并不像我们期望的那样](https://github.com/microsoft/TypeScript/issues/42680)。实际上，得到的类型只包含共有属性，不包含那些非共有的属性。一个变通办法是定义一个特殊的、类似 Omit 的函数来处理这种情况：

```ts
// Define special omit for unions
type UnionOmit<T, K extends string | number | symbol> = T extends unknown ? Omit<T, K> : never;
// Define Entry without the 'id' property
type EntryWithoutId = UnionOmit<Entry, 'id'>;
```

<div class="tasks">

### 练习 9.23-9.30

现在可以给应用做最后的润色了！

#### 9.23: Patientor，第 3 步

定义 *OccupationalHealthcareEntry* 和 *HospitalEntry* 类型，使它们符合新的示例数据。确保访问单个患者的路由时，后端能正确返回记录：

![浏览器正确显示患者的 entries json 数据](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/40.png)

在后端正确地使用类型！目前不需要在后端对记录的所有字段做完整校验，比如只检查 *type* 字段的值正确就够了。

#### 9.24: Patientor，第 4 步

扩展前端的患者页面，列出患者各条记录的 *date*、*description* 和 *diagnoseCodes*。

前端可以使用同样的 *Entry* 类型定义。做这些练习时，直接把后端的定义复制粘贴到前端就够了。

你的方案可以是这样的：

![浏览器显示患者的诊断代码列表](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/41.png)

#### 9.25: Patientor，第 5 步

从 */api/diagnoses* 接口地址获取诊断数据，加到应用状态中。用新的诊断数据显示患者诊断代码对应的描述：

![浏览器显示患者的代码及其描述列表](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/42.png)

#### 9.26: Patientor，第 6 步

扩展患者页面的记录列表，加入记录的详细信息：用一个新组件显示患者记录的其余信息，并区分不同的记录类型。

可以用 [Icons](https://mui.com/components/material-icons/) 或其他 [Material UI](https://mui.com/) 组件，让列表有合适的视觉效果。

应该使用基于 *switch case* 的渲染和*穷尽类型检查*，确保不会遗漏任何情况。

像这样：

![vscode 显示 healthCheckEntry 不能赋给 never 类型的错误](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/35c.png)

列表中的记录*可以*是这个样子：

![浏览器以更美观的格式显示记录及其详情](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/36x.png)

#### 9.27: Patientor，第 7 步

我们已经确定患者可以有不同种类的记录。但应用里还没有给患者添加记录的办法，所以目前它作为电子病历几乎没什么用。

下一个任务是给后端添加接口地址 */api/patients/:id/entries*，通过它可以为患者 POST 一条记录。

记住应用里有不同种类的记录，所以后端应该支持所有这些类型，并检查每种类型至少提供了所有必需字段。

在这个练习里，你很可能需要记起[这个技巧](https://fullstackopen.com/en/part9/grande_finale_patientor#omit-with-unions)。

可以假定诊断代码是以正确格式发送的，并使用例如下面这样的解析函数从请求体中提取它们：

```js
const parseDiagnosisCodes = (object: unknown): Array<Diagnosis['code']> =>  {
  if (!object || typeof object !== 'object' || !('diagnosisCodes' in object)) {
    // we will just trust the data to be in correct form
    return [] as Array<Diagnosis['code']>;
  }

  return object.diagnosisCodes as Array<Diagnosis['code']>;
};
```

#### 9.28: Patientor，第 8 步

后端已经支持添加记录，现在要给前端添加相应功能。在这个练习中，应该添加一个给患者添加记录的表单。患者页面是放置这个表单入口的一个直观位置。

在这个练习里，**支持一种记录类型**就够了。表单里的所有字段都可以是普通文本输入框，输入有效值由用户负责。

提交成功后，新记录应该添加到正确的患者上，患者页面上的记录也应该更新，包含这条新记录。

你的表单可能是这个样子：

![Patientor 新增健康检查记录的表单](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/74new.png)

如果用户在表单中输入了无效值、后端拒绝添加，向用户显示恰当的错误信息：

![浏览器显示 healthCheckRating 不正确（15）的错误](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/75new.png)

#### 9.29: Patientor，第 9 步

扩展你的方案，使它支持*所有记录类型*。

#### 9.30: Patientor，第 10 步

改进创建记录的表单，让用户很难输入错误的日期、诊断代码和健康评级。

改进后的表单可能是这个样子：

![patientor 显示漂亮的日历界面](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/9/76new.png)

诊断代码现在用 Material UI 的[多选框](https://mui.com/material-ui/react-select/#multiple-select)设置，日期用类型为 [date](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/input/date) 的 [Input](https://mui.com/material-ui/api/input/) 元素设置。

### 提交练习与获得学分

本部分的练习和前面各部分一样通过[提交系统](https://studies.cs.helsinki.fi/stats/courses/fs-typescript)提交，但与前面各部分不同的是，提交到另一个「课程实例」。记住，至少完成 24 个练习才能通过本部分！

完成练习并想获得学分时，通过练习提交系统告诉我们你已完成课程：

![提交](https://cdn.jsdelivr.net/gh/fullstack-hy2020/fullstack-hy2020.github.io@source/src/content/images/11/21.png)

**注意**，要登记学分，你需要注册相应的课程部分，更多信息见[这里](https://fullstackopen.com/en/part0/general_info#parts-and-completion)。

点击其中一个旗帜图标，可以下载完成本部分的证书。旗帜图标对应证书的语言。

</div>
